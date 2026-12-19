"""The sources a person sees: which are listed and counted, and their names.

A source no control reads (the Secure Score export) can still be imported, but it
is left out of the source lists and counts of the evidence page, Home and the
report. A file of a source of several tools that names no tool reads "another
tool". The database test needs PostgreSQL (DATABASE_URL) and is skipped without
it, as the other database tests are.
"""

from datetime import timedelta
from pathlib import Path

from sqlalchemy.ext.asyncio import AsyncEngine, async_sessionmaker

from app.checks.library import load_library
from app.evidence.assurance import Assurance
from app.evidence.expiry import Freshness
from app.evidence.service import EvidenceView, NewEvidence
from app.importers.registry import build_default_registry
from app.settings import Settings
from app.sources import (
    INTERNAL_SOURCES,
    UNREAD_SOURCES,
    control_sources,
    is_listed,
    is_shown,
    source_name,
)
from app.ui.reports import used_sources
from app.ui.viewmodels import ANOTHER_TOOL, evidence_facts, source_rows
from helpers import NOW, create_test_client, make_context, upload

LIBRARY = load_library()
SECURE_SCORE = "secure-score"
NETWORK_CSV = (
    b"record_type,device_id,rule_enabled,direction,action,source,destination_port\n"
    b"rule,sg-1,true,inbound,allow,any,22\n"
)
SCORE_CSV = b"Date,Score\n2026-10-10T00:00:00Z,50\n"


def view(item_id: int, code: str, tool: str | None = None) -> EvidenceView:
    captured = NOW - timedelta(days=1)
    return EvidenceView(
        item_id=item_id,
        source_code=code,
        assurance=Assurance.AUTOMATIC_EXPORT,
        captured_at=captured,
        expires_at=captured + timedelta(days=35),
        freshness=Freshness.CURRENT,
        revisions=1,
        files_kept=0,
        sha256="ab" * 32,
        size_bytes=10,
        tool=tool,
    )


def test_the_unread_sources_are_the_importers_no_control_reads() -> None:
    read = {code for codes in control_sources(LIBRARY).values() for code in codes}
    importers = set(build_default_registry().source_codes())
    unread = importers - read - INTERNAL_SOURCES
    assert unread == set(UNREAD_SOURCES)
    assert SECURE_SCORE in UNREAD_SOURCES
    # It can still be imported, and Import evidence still lists it.
    assert is_shown(SECURE_SCORE) and not is_listed(SECURE_SCORE)
    assert all(is_listed(code) for code in read)


def test_the_sources_table_and_its_count_leave_out_a_source_no_control_reads() -> None:
    views = [view(1, SECURE_SCORE), view(2, "backup-export")]
    rows = source_rows(views, ["backup-export", "leavers-csv", SECURE_SCORE])
    assert [row.code for row in rows] == ["backup-export", "leavers-csv"]
    assert source_name(SECURE_SCORE) not in {row.name for row in rows}
    facts = evidence_facts(rows, views)
    assert facts.sources == 2


def test_a_file_that_names_no_tool_is_another_tool_after_the_named_ones() -> None:
    views = [
        view(1, "network-export", "cloudflare"),
        view(2, "network-export", None),
        view(3, "network-export", "aws"),
    ]
    (row,) = source_rows(views, [])
    assert row.name == f"Network export (aws, cloudflare, {ANOTHER_TOOL})"
    assert ANOTHER_TOOL == "another tool"
    assert "unnamed" not in row.name


async def test_the_report_data_sources_leave_out_a_source_no_control_reads(
    db_engine: AsyncEngine, settings: Settings, tmp_path: Path
) -> None:
    ctx = make_context(settings, tmp_path)
    client_id = await create_test_client(db_engine, ctx)
    captured = NOW - timedelta(days=1)
    ids = []
    for code, data in ((SECURE_SCORE, SCORE_CSV), ("network-export", NETWORK_CSV)):
        evidence = NewEvidence(
            source_code=code,
            assurance=Assurance.AUTOMATIC_EXPORT,
            captured_at=captured,
            data=data,
        )
        ids.append((await upload(db_engine, ctx, client_id, evidence)).item_id)
    factory = async_sessionmaker(db_engine, expire_on_commit=False)
    async with factory() as session:
        names = await used_sources(session, client_id, ids)
    assert names == (source_name("network-export"),)
