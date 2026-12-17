"""The Development seed (DEV_SEED=1): synthetic clients, and one sign-in account.

The Development site shows what a customer install shows, and a customer install
has one account: the administrator the first-run page creates. The seed makes no
account. Earlier releases made the accounts named in DEV_SEED_ACCOUNTS; at start
the seed deactivates each account it made then (an account whose `user.created`
audit row says `dev_seed`), so it can no longer sign in and is no longer listed.
The account row and every audit row that names it stay, so the history keeps its
names; the last active account is never deactivated.

The seed refuses to run unless BASE_URL is localhost or the host DEV_SEED_HOST
names, so a copy of the settings on Stage or production does nothing.

It makes synthetic clients with evidence from every source of the product
(app/devdata.py), so each page can be tried from the interface: DEV_SEED_DATA=0
turns that part off. A client is made once, by its name; a client that exists is
left as it is (delete it on the System page and restart to make it again). The
files are invented, hold no password or real name, and are never real data.
"""

import asyncio
import logging
import os
import re
from collections.abc import Mapping
from dataclasses import dataclass
from datetime import UTC, datetime, timedelta
from urllib.parse import urlparse

from sqlalchemy import func, select, text
from sqlalchemy.exc import SQLAlchemyError
from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker

from app import devdata
from app.audit import add_audit_event
from app.auth import SETUP_LOCK_KEY
from app.checks.library import ControlLibraryError, Library, load_library
from app.clients import create_client
from app.crypto import FieldCipher
from app.db import make_engine
from app.dns_service import look_up_dns, store_dns_check
from app.evidence.assurance import Assurance
from app.evidence.errors import EvidenceError
from app.evidence.files import FileStore
from app.evidence.locking import lock_client
from app.evidence.service import EvidenceContext, NewEvidence, add_evidence
from app.importers.registry import build_default_registry
from app.models import AppUser, AuditEvent, Client
from app.posture import load_live
from app.settings import Settings
from app.snapshots import store_snapshot
from app.sources import DNS_SOURCE

logger = logging.getLogger(__name__)

ENABLE_VARIABLE = "DEV_SEED"
DATA_VARIABLE = "DEV_SEED_DATA"
# The one host besides localhost that may be seeded: the host of the Development
# site, given by the deployment (never written in the code).
HOST_VARIABLE = "DEV_SEED_HOST"
HOST_PATTERN = re.compile(
    r"^(?=.{1,253}$)[a-z0-9](?:[a-z0-9-]{0,61}[a-z0-9])?"
    r"(?:\.[a-z0-9](?:[a-z0-9-]{0,61}[a-z0-9])?)+$"
)
LOCAL_HOSTS = frozenset({"localhost", "127.0.0.1", "::1"})


@dataclass(frozen=True)
class SeedResult:
    """What one run did to the accounts an earlier seed made, by sign-in name."""

    retired: tuple[str, ...] = ()
    kept: tuple[str, ...] = ()


def seed_enabled(env: Mapping[str, str]) -> bool:
    return env.get(ENABLE_VARIABLE, "").strip() == "1"


def allowed_host(env: Mapping[str, str]) -> str | None:
    """The host DEV_SEED_HOST names, or None when it is unset or not a host name.

    It must be a full host name (letters, digits, hyphens and dots, at least one
    dot): no scheme, port, path or wildcard, so it matches exactly one site.
    """
    host = env.get(HOST_VARIABLE, "").strip().lower()
    return host if HOST_PATTERN.match(host) else None


def environment_problem(base_url: str, env: Mapping[str, str]) -> str | None:
    """Why this deployment must not be seeded, or None for Development or local.

    A localhost address may always be seeded. Any other address only when its
    host is exactly the host DEV_SEED_HOST names; unset, only localhost is.
    """
    host = (urlparse(base_url).hostname or "").lower()
    if host in LOCAL_HOSTS:
        return None
    allowed = allowed_host(env)
    if allowed is None:
        if env.get(HOST_VARIABLE, "").strip():
            return f"{HOST_VARIABLE} is not a host name"
        return f"BASE_URL is not localhost and {HOST_VARIABLE} is not set"
    if host != allowed:
        return f"the host of BASE_URL is not the host {HOST_VARIABLE} names"
    return None


async def retire_seeded_accounts(session: AsyncSession) -> SeedResult:
    """Deactivate every active account an earlier seed made; the caller commits.

    Deactivating keeps the row, so the audit trail, reports and exports that name
    the account keep their names; deleting it would leave them pointing at no one.
    An account that is the last active one is kept, so the site never loses its
    only sign-in.
    """
    await session.execute(
        text("SELECT pg_advisory_xact_lock(:key)"), {"key": SETUP_LOCK_KEY}
    )
    created = await session.execute(
        select(AuditEvent.target_id, AuditEvent.detail).where(
            AuditEvent.action == "user.created",
            AuditEvent.target_type == "app_user",
        )
    )
    seeded = {
        int(target)
        for target, detail in created.all()
        if target is not None and target.isdecimal() and detail.get("dev_seed") is True
    }
    retired: list[str] = []
    kept: list[str] = []
    if not seeded:
        return SeedResult()
    users = await session.execute(
        select(AppUser)
        .where(AppUser.id.in_(seeded), AppUser.is_active.is_(True))
        .order_by(AppUser.id)
    )
    for user in users.scalars():
        others = await session.execute(
            select(func.count(AppUser.id)).where(
                AppUser.is_active.is_(True), AppUser.id != user.id
            )
        )
        if int(others.scalar_one()) == 0:
            logger.warning(
                "dev seed: %s kept, it is the only active account", user.username
            )
            kept.append(user.username)
            continue
        user.is_active = False
        add_audit_event(
            session,
            "user.deactivated",
            target_type="app_user",
            target_id=user.id,
            detail={"dev_seed": True},
        )
        retired.append(user.username)
    return SeedResult(retired=tuple(retired), kept=tuple(kept))


async def _run(database_url: str) -> SeedResult:
    engine = make_engine(database_url)
    try:
        async with async_sessionmaker(engine)() as session, session.begin():
            return await retire_seeded_accounts(session)
    finally:
        await engine.dispose()


def run_dev_seed(settings: Settings, env: Mapping[str, str] | None = None) -> None:
    """Run the Development seed when DEV_SEED=1; never stop the web role.

    A refusal or a database error is logged (by type, never with the statement,
    which carries a password hash) and start-up goes on.
    """
    source = os.environ if env is None else env
    if not seed_enabled(source):
        return
    problem = environment_problem(settings.base_url, source)
    if problem is not None:
        logger.error("dev seed: refused, %s", problem)
        return
    try:
        result = asyncio.run(_run(settings.database_url))
    except (SQLAlchemyError, OSError) as error:
        logger.error("dev seed: failed, %s", type(error).__name__)
    else:
        logger.info(
            "dev seed: accounts, %d retired, %d kept",
            len(result.retired),
            len(result.kept),
        )
    if data_enabled(source):
        run_dev_data(settings)


# --- synthetic clients and evidence ---------------------------------------------------


@dataclass(frozen=True)
class Stage:
    """One round of evidence for a client and the report made after it.

    The files are captured `age_days` days (and an hour) ago in the shape of
    `profile`; the report is made as of `report_days` days ago, or not at all.
    """

    age_days: int
    profile: str
    report_days: int | None


@dataclass(frozen=True)
class DemoClient:
    """A synthetic client: its name, its rounds of evidence and what else it has."""

    name: str
    stages: tuple[Stage, ...] = ()
    sources: tuple[str, ...] = devdata.SOURCES
    manual: bool = False


# The names a customer would see: plausible small businesses, each marked
# "(synthetic)". Before 27.0.0 the four were named after their role ("Seed Tidy
# Ltd" and so on); a client still under its former name is renamed, so the
# Development site keeps its history under the new name (FORMER_NAMES).
TIDY_CLIENT = "Ashby Dental Ltd (synthetic)"
GAPS_CLIENT = "Kestrel Print Ltd (synthetic)"
STALE_CLIENT = "Holm Builders Ltd (synthetic)"
EMPTY_CLIENT = "Mill Bakery Ltd (synthetic)"
FORMER_NAMES = {
    "Seed Tidy Ltd (synthetic)": TIDY_CLIENT,
    "Seed Gaps Ltd (synthetic)": GAPS_CLIENT,
    "Seed Stale Ltd (synthetic)": STALE_CLIENT,
    "Seed Empty Ltd (synthetic)": EMPTY_CLIENT,
}

# A client improving over two months, one that stays weak, one whose evidence went
# stale before its only report, and one with nothing yet (the empty states).
DEMO_CLIENTS = (
    DemoClient(
        TIDY_CLIENT,
        (
            Stage(60, devdata.GAPS, 60),
            Stage(30, devdata.TIDY, 30),
            Stage(0, devdata.TIDY, 0),
        ),
        manual=True,
    ),
    DemoClient(
        GAPS_CLIENT,
        (
            Stage(60, devdata.GAPS, 60),
            Stage(30, devdata.GAPS, 30),
            Stage(0, devdata.GAPS, 0),
        ),
    ),
    DemoClient(
        STALE_CLIENT,
        (Stage(75, devdata.TIDY, 0),),
        sources=(
            "entra-registration",
            "device-inventory",
            "backup-export",
            "network-export",
        ),
    ),
    DemoClient(EMPTY_CLIENT),
)
MANUAL_REVIEWER = "Office Manager"
# A manual artefact (a file, a reviewer and a date) and an attestation (a statement
# with no file), each under a source name of its own.
MANUAL_ARTEFACT_SOURCE = "incident-plan"
ATTESTATION_SOURCE = "access-review"
MANUAL_ARTEFACT_TEXT = (
    b"Synthetic incident response plan.\nOwner: the office manager.\n"
    b"No real procedure, contact or credential is described here.\n"
)
REPORT_PERIOD_DAYS = 89


@dataclass(frozen=True)
class DemoResult:
    """What one run of the synthetic data did. Names and counts only."""

    created: tuple[str, ...] = ()
    unchanged: tuple[str, ...] = ()
    renamed: tuple[str, ...] = ()
    evidence: int = 0
    reports: int = 0


def data_enabled(env: Mapping[str, str]) -> bool:
    """On unless DEV_SEED_DATA is 0 (the accounts are checked either way)."""
    return env.get(DATA_VARIABLE, "").strip() != "0"


def evidence_context(settings: Settings) -> EvidenceContext:
    return EvidenceContext(
        files=FileStore(settings.evidence_dir),
        cipher=FieldCipher(settings.fernet_key),
        importers=build_default_registry(),
        settings=settings,
    )


async def seed_stage(
    session: AsyncSession,
    ctx: EvidenceContext,
    library: Library,
    client: DemoClient,
    stage: Stage,
    client_id: int,
    now: datetime,
) -> tuple[int, int]:
    """Add the files of one round, then make its report. Returns (items, reports)."""
    captured = now - timedelta(days=stage.age_days, hours=1)
    added = 0
    for seed in devdata.seed_files(stage.profile, captured):
        if seed.source_code in client.sources:
            evidence = NewEvidence(
                source_code=seed.source_code,
                assurance=Assurance.AUTOMATIC_EXPORT,
                captured_at=captured,
                data=seed.data,
            )
            await add_evidence(session, ctx, client_id, evidence, now)
            added += 1
    if DNS_SOURCE in client.sources:
        check = await look_up_dns(
            devdata.SeedResolver(stage.profile),
            [devdata.MAIL_DOMAINS[stage.profile]],
            devdata.SELECTORS,
            (),
            now=captured,
        )
        await store_dns_check(session, ctx, client_id, check, now=now)
        added += 1
    if stage.report_days is None:
        return added, 0
    as_of = now - timedelta(days=stage.report_days)
    await lock_client(session, client_id)
    live = await load_live(session, library, client_id, as_of)
    end = as_of.date()
    await store_snapshot(
        session,
        client_id,
        live.snapshot,
        end - timedelta(days=REPORT_PERIOD_DAYS),
        end,
    )
    return added, 1


async def seed_manual_evidence(
    session: AsyncSession, ctx: EvidenceContext, client_id: int, now: datetime
) -> int:
    """One manual artefact and one attestation, the two other assurance levels."""
    artefact_at = now - timedelta(days=10)
    await add_evidence(
        session,
        ctx,
        client_id,
        NewEvidence(
            source_code=MANUAL_ARTEFACT_SOURCE,
            assurance=Assurance.MANUAL_ARTEFACT,
            captured_at=artefact_at,
            data=MANUAL_ARTEFACT_TEXT,
            reviewer=MANUAL_REVIEWER,
            reviewed_on=artefact_at.date(),
            note="Synthetic manual artefact for the Development site.",
        ),
        now,
    )
    attested_at = now - timedelta(days=5)
    await add_evidence(
        session,
        ctx,
        client_id,
        NewEvidence(
            source_code=ATTESTATION_SOURCE,
            assurance=Assurance.ATTESTATION,
            captured_at=attested_at,
            reviewer=MANUAL_REVIEWER,
            reviewed_on=attested_at.date(),
            note="Synthetic attestation: access was reviewed. No file is kept.",
        ),
        now,
    )
    return 2


async def rename_former_clients(session: AsyncSession) -> list[str]:
    """Give a client still under a former seed name its new name; its evidence,
    reports and audit trail stay with it. A new name already taken leaves the
    client as it is. Returns the new names given."""
    given: list[str] = []
    for former, name in FORMER_NAMES.items():
        client = (
            await session.execute(select(Client).where(Client.name == former).limit(1))
        ).scalar_one_or_none()
        if client is None:
            continue
        taken = select(Client.id).where(func.lower(Client.name) == func.lower(name))
        if (await session.execute(taken.limit(1))).first() is not None:
            continue
        client.name = name
        add_audit_event(
            session,
            "client.renamed",
            target_type="client",
            target_id=client.id,
            detail={"reason": "development seed names"},
        )
        given.append(name)
    await session.flush()
    return given


async def seed_demo_data(
    session_factory: async_sessionmaker[AsyncSession],
    ctx: EvidenceContext,
    library: Library,
    now: datetime,
) -> DemoResult:
    """Make the synthetic clients that do not exist yet, one transaction each.

    A client is found by its name; one that exists is left as it is, so a second run
    changes nothing. A failure rolls back the client it happened in only.
    """
    created: list[str] = []
    unchanged: list[str] = []
    renamed: list[str] = []
    evidence = 0
    reports = 0
    async with session_factory() as session, session.begin():
        await session.execute(
            text("SELECT pg_advisory_xact_lock(:key)"), {"key": SETUP_LOCK_KEY}
        )
        renamed = await rename_former_clients(session)
    for client in DEMO_CLIENTS:
        async with session_factory() as session, session.begin():
            await session.execute(
                text("SELECT pg_advisory_xact_lock(:key)"), {"key": SETUP_LOCK_KEY}
            )
            found = await session.execute(
                select(Client.id).where(Client.name == client.name).limit(1)
            )
            if found.first() is not None:
                unchanged.append(client.name)
                continue
            row = await create_client(session, ctx.cipher, client.name)
            for stage in client.stages:
                items, made = await seed_stage(
                    session, ctx, library, client, stage, row.id, now
                )
                evidence += items
                reports += made
            if client.manual:
                evidence += await seed_manual_evidence(session, ctx, row.id, now)
            created.append(client.name)
    return DemoResult(
        tuple(created), tuple(unchanged), tuple(renamed), evidence, reports
    )


async def _run_data(settings: Settings, now: datetime) -> DemoResult:
    engine = make_engine(settings.database_url)
    try:
        factory = async_sessionmaker(engine, expire_on_commit=False)
        return await seed_demo_data(
            factory, evidence_context(settings), load_library(), now
        )
    finally:
        await engine.dispose()


def run_dev_data(settings: Settings, now: datetime | None = None) -> None:
    """Make the synthetic clients; never stop the web role (the type is logged)."""
    moment = now or datetime.now(UTC).replace(minute=0, second=0, microsecond=0)
    try:
        result = asyncio.run(_run_data(settings, moment))
    except (SQLAlchemyError, OSError, EvidenceError, ControlLibraryError) as error:
        logger.error("dev seed: data failed, %s", type(error).__name__)
        return
    logger.info(
        "dev seed: data, %d clients created, %d unchanged, %d renamed, "
        "%d evidence items, %d reports",
        len(result.created),
        len(result.unchanged),
        len(result.renamed),
        result.evidence,
        result.reports,
    )
