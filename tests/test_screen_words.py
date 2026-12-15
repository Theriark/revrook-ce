"""The words the application writes for a person: schedules, size limits, the
export README and the names of sources, as the screens name them."""

from types import SimpleNamespace
from typing import Any

import pytest

from app import dataexport
from app.dataexport import FORMULA_STARTS, README, ExportTooLargeError, _Budget, cell
from app.importers.base import ImportRejectedError
from app.importers.framework import MAX_JSON_BYTES, check_json_size
from app.importers.preview import editor_adapters
from app.importers.registry import build_default_registry
from app.limits import file_too_large, megabytes
from app.settings import Settings
from app.sources import source_name
from app.system import ScheduleLine, when_words
from app.ui import explorer, profiles
from app.worker.scheduler import DEFAULT_SCHEDULES
from helpers import FakeClock


def schedule(name: str, kind: str, cron: str, client: str | None) -> ScheduleLine:
    return ScheduleLine(
        id=1,
        name=name,
        kind=kind,
        cron=cron,
        enabled=True,
        client_name=client,
        last_run_at=None,
        next_run_at=None,
    )


# --- the schedules of the System page -----------------------------------------------


def test_the_schedules_the_application_makes_read_in_words() -> None:
    weekly = schedule(
        "dns-check-client-21", "dns-check", "0 5 * * 1", "Kestrel Print Ltd"
    )
    assert weekly.title == "Public DNS check of Kestrel Print Ltd"
    assert weekly.kind_text == "Public DNS check"
    assert weekly.when_text == "Mondays at 05:00 UTC"
    assert not weekly.when_is_expression
    # The API keeps the codes.
    assert weekly.name == "dns-check-client-21" and weekly.kind == "dns-check"
    lines = [schedule(name, kind, cron, None) for name, kind, cron in DEFAULT_SCHEDULES]
    assert [(line.title, line.when_text) for line in lines] == [
        ("Expiry reminders", "Every day at 06:00 UTC"),
        ("Retention clean-up", "Every day at 03:30 UTC"),
    ]
    report = schedule(
        "snapshot-request-7-20261017T120000-a1b2c3", "snapshot-build", "@once", "A Ltd"
    )
    assert report.title == "Report of A Ltd" and report.when_text == "Once"


def test_a_schedule_named_by_a_person_keeps_its_name_and_its_expression() -> None:
    line = schedule("night-check", "dns-check", "*/15 2-4 * * 1-5", "A Ltd")
    assert line.title == "night-check"
    assert line.kind_text == "Public DNS check"
    assert line.when_text == "*/15 2-4 * * 1-5" and line.when_is_expression
    assert (
        schedule("x", "something-new", "0 1 * * *", None).kind_text == "something-new"
    )


@pytest.mark.parametrize(
    ("cron", "words"),
    [
        ("0 5 * * 1", "Mondays at 05:00 UTC"),
        ("0 5 * * 0", "Sundays at 05:00 UTC"),
        ("0 5 * * 7", "Sundays at 05:00 UTC"),
        ("0 6 * * *", "Every day at 06:00 UTC"),
        ("30 3 * * *", "Every day at 03:30 UTC"),
        ("@once", "Once"),
        ("0 24 * * *", None),
        ("0 0 1 * *", None),
        ("@daily", None),
    ],
)
def test_an_expression_in_words(cron: str, words: str | None) -> None:
    assert when_words(cron) == words


# --- one wording and one unit for the errors ----------------------------------------


def test_a_size_limit_is_written_in_mb_as_the_settings_show_it() -> None:
    assert megabytes(20 * 1024 * 1024) == "20 MB"
    assert megabytes(256 * 1024 * 1024) == "256 MB"
    assert file_too_large(20_971_520) == "The file is larger than the limit of 20 MB."
    with pytest.raises(ImportRejectedError) as raised:
        check_json_size(b" " * (MAX_JSON_BYTES + 1))
    assert str(raised.value) == "The file is larger than the limit of 20 MB."


def test_the_export_limit_names_its_size_in_mb_and_the_guide_in_words() -> None:
    budget = _Budget(limit=dataexport.MAX_EXPORT_BYTES)
    with pytest.raises(ExportTooLargeError) as raised:
        budget.spend(dataexport.MAX_EXPORT_BYTES + 1)
    message = str(raised.value)
    assert "256 MB of data" in message and "MiB" not in message
    assert "the operations guide, docs/operations.md, section Backup" in message
    assert "(see " not in message


def test_a_missing_client_is_worded_as_on_every_other_page() -> None:
    assert explorer.NO_SUCH_CLIENT == "There is no client with this id."


# --- the README of the export --------------------------------------------------------


def test_the_readme_names_every_start_the_export_guards() -> None:
    text = " ".join(README.split())
    assert "=, +, -, @, a tab or a carriage return" in text
    assert set(FORMULA_STARTS) == {"=", "+", "-", "@", "\t", "\r"}
    for start in FORMULA_STARTS:
        assert cell(f"{start}1+1") == f"'{start}1+1"
    assert cell("1+1") == "1+1" and cell(-1) == "-1"


# --- the names of the sources in the profile editor ---------------------------------


async def test_the_profile_editor_has_the_names_of_import_evidence(
    monkeypatch: pytest.MonkeyPatch, settings: Settings
) -> None:
    async def no_clients(request: Any) -> list[tuple[int, str]]:
        return []

    monkeypatch.setattr(profiles, "_clients", no_clients)
    registry = build_default_registry()
    state = SimpleNamespace(importers=registry, settings=settings, clock=FakeClock())
    request: Any = SimpleNamespace(app=SimpleNamespace(state=state))
    context = await profiles._base_context(request, user=SimpleNamespace(id=1))  # type: ignore[arg-type]
    codes = [code for code, _ in context["sources"]]
    assert codes == [adapter.source_code for adapter in editor_adapters(registry)]
    assert context["source_names"] == {code: source_name(code) for code in codes}
    assert context["source_names"]["backup-export"] == "Backup jobs export"
    assert all(name != code for code, name in context["source_names"].items())
