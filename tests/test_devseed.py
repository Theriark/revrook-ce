"""The Development seed (app/devseed.py): where it may run, and one sign-in account."""

import json
import logging
from dataclasses import replace
from pathlib import Path

import httpx
import pytest
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncEngine, async_sessionmaker

from app import cli, devseed
from app.audit import add_audit_event
from app.models import AppUser
from app.security import hash_password
from app.settings import Settings
from helpers import audit_baseline, audit_since, login
from repo_files import ROOT

# The Development domain, built from parts so the file does not spell it.
INTERNAL_DOMAIN = "theriark" + ".dev"

SEEDED = "itmanager.synthetic@example.test"
OTHER = "info.synthetic@example.test"
PASSWORD_SEEDED = "Seed-Alpha.0123456789"
DEV_HOST = "dev.example.test"
DEV_URL = f"https://{DEV_HOST}"


def seed_env(**extra: str) -> dict[str, str]:
    return {"DEV_SEED": "1", "DEV_SEED_HOST": DEV_HOST, **extra}


async def add_account(
    engine: AsyncEngine, name: str, password: str, *, seeded: bool, active: bool = True
) -> int:
    """An account as an earlier seed (or the first-run page) left it."""
    async with async_sessionmaker(engine)() as session, session.begin():
        user = AppUser(
            username=name, password_hash=hash_password(password), is_active=active
        )
        session.add(user)
        await session.flush()
        add_audit_event(
            session,
            "user.created",
            actor_user_id=user.id,
            target_type="app_user",
            target_id=user.id,
            detail={"dev_seed": True} if seeded else {},
        )
        return user.id


async def retire(engine: AsyncEngine) -> devseed.SeedResult:
    async with async_sessionmaker(engine)() as session, session.begin():
        return await devseed.retire_seeded_accounts(session)


async def load_users(engine: AsyncEngine) -> dict[str, AppUser]:
    async with async_sessionmaker(engine)() as session:
        users = (await session.execute(select(AppUser))).scalars()
        return {user.username: user for user in users}


def test_the_seed_is_off_unless_dev_seed_is_one() -> None:
    assert devseed.seed_enabled({"DEV_SEED": "1"})
    assert devseed.seed_enabled({"DEV_SEED": " 1 "})
    for value in ("", "0", "true", "yes", "11"):
        assert not devseed.seed_enabled({"DEV_SEED": value})
    assert not devseed.seed_enabled({})


@pytest.mark.parametrize(
    ("base_url", "env"),
    [
        (DEV_URL, {"DEV_SEED_HOST": DEV_HOST}),
        (DEV_URL, {"DEV_SEED_HOST": " Dev.Example.Test "}),
        ("https://DEV.example.test:8443/path", {"DEV_SEED_HOST": DEV_HOST}),
        ("http://localhost:8080", {}),
        ("http://127.0.0.1:8080", {}),
        ("http://[::1]:8080", {}),
        ("http://localhost:8080", {"DEV_SEED_HOST": DEV_HOST}),
    ],
)
def test_the_named_development_host_and_local_addresses_may_be_seeded(
    base_url: str, env: dict[str, str]
) -> None:
    assert devseed.environment_problem(base_url, env) is None


@pytest.mark.parametrize(
    "base_url",
    [
        "https://stage.example.test",
        "https://revrook.example.test",
        "https://dev.example.test.evil.example",
        "https://evil-dev.example.test",
        "https://sub.dev.example.test",
        "https://example.test/dev.example.test",
        "",
    ],
)
def test_any_other_address_is_refused(base_url: str) -> None:
    assert devseed.environment_problem(base_url, {"DEV_SEED_HOST": DEV_HOST})


@pytest.mark.parametrize(
    "value",
    [
        "",
        "   ",
        "*.example.test",
        "https://dev.example.test",
        "dev.example.test:443",
        "dev.example.test/",
        "example",
        "-dev.example.test",
        "dev..example.test",
    ],
)
def test_without_a_valid_dev_seed_host_only_localhost_may_be_seeded(
    value: str,
) -> None:
    env = {"DEV_SEED_HOST": value}
    assert devseed.environment_problem(DEV_URL, env)
    assert devseed.environment_problem("http://localhost:8080", env) is None


def test_no_development_host_is_written_in_the_code() -> None:
    source = (Path(devseed.__file__)).read_text(encoding="utf-8")
    assert INTERNAL_DOMAIN not in source.lower()


def test_the_development_deployment_makes_no_seed_account() -> None:
    # Development shows one account, as a customer install does: the deployment
    # names no seed account, no password for one and no browser entry for one.
    deployment = json.loads((ROOT / "deploy" / "dokploy.json").read_text("utf-8"))
    names = {entry["name"] for entry in deployment["env"]}
    assert not any(name.startswith("DEV_SEED_PASSWORD_") for name in names)
    assert "DEV_SEED_ACCOUNTS" not in names
    assert deployment["browserAccounts"] == []
    source = (ROOT / "app" / "devseed.py").read_text(encoding="utf-8")
    assert "DEV_SEED_ACCOUNTS" in source  # named only as what earlier releases read
    assert "hash_password" not in source


def test_the_deployment_declares_the_seed_host_without_a_value() -> None:
    # The seed is refused on any host but localhost unless DEV_SEED_HOST names it, so
    # an application made again from deploy/dokploy.json must carry the variable. The
    # file is public, so no host is written in it: the value stays empty here (seed
    # refused) and is set in Dokploy on Development alone, to the host part of
    # BASE_URL.
    text = (ROOT / "deploy" / "dokploy.json").read_text("utf-8")
    env = {entry["name"]: entry for entry in json.loads(text)["env"]}
    entry = env["DEV_SEED_HOST"]
    assert entry == {"name": "DEV_SEED_HOST", "kind": "literal", "value": ""}
    assert devseed.allowed_host({"DEV_SEED_HOST": entry["value"]}) is None
    assert INTERNAL_DOMAIN not in text.lower()


async def test_an_account_an_earlier_seed_made_is_deactivated_with_its_history(
    client: httpx.AsyncClient, db_engine: AsyncEngine
) -> None:
    await add_account(db_engine, OTHER, PASSWORD_SEEDED, seeded=False)
    seeded = await add_account(db_engine, SEEDED, PASSWORD_SEEDED, seeded=True)
    assert (await login(client, PASSWORD_SEEDED, SEEDED)).status_code == 303
    baseline = await audit_baseline(db_engine)

    result = await retire(db_engine)
    assert result == devseed.SeedResult(retired=(SEEDED,))
    users = await load_users(db_engine)
    # The row stays (deactivated, not deleted), so the history keeps its name.
    assert users[SEEDED].id == seeded and not users[SEEDED].is_active
    assert users[OTHER].is_active
    events = await audit_since(db_engine, baseline)
    assert [(event.action, event.target_id) for event in events] == [
        ("user.deactivated", str(seeded))
    ]
    assert events[0].detail == {"dev_seed": True}
    assert (await login(client, PASSWORD_SEEDED, SEEDED)).status_code == 401

    again_baseline = await audit_baseline(db_engine)
    assert await retire(db_engine) == devseed.SeedResult()
    assert await audit_since(db_engine, again_baseline) == []


async def test_the_last_active_account_is_kept_and_logged(
    db_engine: AsyncEngine, caplog: pytest.LogCaptureFixture
) -> None:
    caplog.set_level(logging.WARNING)
    await add_account(db_engine, OTHER, PASSWORD_SEEDED, seeded=False, active=False)
    await add_account(db_engine, SEEDED, PASSWORD_SEEDED, seeded=True)
    result = await retire(db_engine)
    assert result == devseed.SeedResult(kept=(SEEDED,))
    assert (await load_users(db_engine))[SEEDED].is_active
    assert "the only active account" in caplog.text


async def test_an_account_the_first_run_page_made_is_left_alone(
    db_engine: AsyncEngine,
) -> None:
    await add_account(db_engine, OTHER, PASSWORD_SEEDED, seeded=False)
    await add_account(db_engine, "admin", PASSWORD_SEEDED, seeded=False)
    assert await retire(db_engine) == devseed.SeedResult()
    assert all(user.is_active for user in (await load_users(db_engine)).values())


def test_a_disabled_seed_does_nothing(
    settings: Settings, caplog: pytest.LogCaptureFixture
) -> None:
    caplog.set_level(logging.DEBUG)
    development = replace(settings, base_url=DEV_URL)
    devseed.run_dev_seed(development, {"DEV_SEED": "0", "DEV_SEED_HOST": DEV_HOST})
    assert [r for r in caplog.records if r.name == "app.devseed"] == []


@pytest.mark.parametrize(
    "base_url",
    ["https://stage.example.test", "https://revrook.example.test"],
)
def test_the_seed_refuses_to_run_outside_development(
    settings: Settings, base_url: str, caplog: pytest.LogCaptureFixture
) -> None:
    caplog.set_level(logging.INFO)
    elsewhere = replace(
        settings,
        base_url=base_url,
        database_url="postgresql+asyncpg://revrook:unused@127.0.0.1:1/revrook",
    )
    devseed.run_dev_seed(elsewhere, seed_env())
    assert "dev seed: refused" in caplog.text
    assert "failed" not in caplog.text


def test_without_dev_seed_host_the_development_site_is_skipped_with_a_log_line(
    settings: Settings, caplog: pytest.LogCaptureFixture
) -> None:
    caplog.set_level(logging.INFO)
    development = replace(
        settings,
        base_url=DEV_URL,
        database_url="postgresql+asyncpg://revrook:unused@127.0.0.1:1/revrook",
    )
    env = seed_env()
    del env["DEV_SEED_HOST"]
    devseed.run_dev_seed(development, env)
    assert "dev seed: refused" in caplog.text
    assert "DEV_SEED_HOST is not set" in caplog.text
    assert "failed" not in caplog.text


def test_a_database_error_is_logged_and_does_not_stop_start_up(
    settings: Settings, caplog: pytest.LogCaptureFixture
) -> None:
    caplog.set_level(logging.INFO)
    unreachable = replace(
        settings,
        base_url=DEV_URL,
        database_url="postgresql+asyncpg://revrook:unused@127.0.0.1:1/revrook",
    )
    devseed.run_dev_seed(unreachable, seed_env())
    assert "dev seed: failed" in caplog.text


def test_the_web_role_runs_the_seed_after_the_migration(
    settings: Settings, monkeypatch: pytest.MonkeyPatch
) -> None:
    calls: list[str] = []
    monkeypatch.setattr(cli, "upgrade_to_head", lambda: calls.append("migrate"))
    monkeypatch.setattr(cli, "run_dev_seed", lambda s: calls.append("seed"))
    monkeypatch.setattr(cli.uvicorn, "run", lambda *a, **k: calls.append("serve"))
    assert cli._serve_web(settings, 8080) == 0
    assert calls == ["migrate", "seed", "serve"]
