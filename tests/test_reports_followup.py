"""Report follow-ups, each with a test.

The tests that need PostgreSQL (DATABASE_URL) are skipped without it. The others read
files or render reports and run anywhere.
"""

import asyncio
import re
from collections.abc import Mapping, Sequence
from dataclasses import replace
from datetime import UTC, timedelta
from fractions import Fraction
from pathlib import Path
from typing import Any

import httpx
import pytest
from sqlalchemy import delete
from sqlalchemy.ext.asyncio import AsyncEngine, async_sessionmaker

from app.checks.identity import NO_DEFAULTS_READING
from app.checks.library import load_library
from app.clients import create_client
from app.evidence.errors import ClientNotFoundError
from app.evidence.locking import lock_client
from app.evidence.service import EvidenceContext
from app.models import Client, ReportExport
from app.reports.completeness import completeness_problems
from app.reports.disclaimer import DISCLAIMER, GENERATED_WITH
from app.reports.export import ExportNotFoundError, export_report, read_export
from app.reports.render import QBR, render_report, running_footer
from app.reports.render import _waiting as waiting_of
from app.reports.view import ReportError, ReportView, build_view
from app.scoring.snapshot import parse_snapshot, render_snapshot
from app.textcheck import control_character
from app.ui import reports as ui_reports
from app.ui.viewmodels import reason_text
from helpers import create_test_client
from tools import report_clients
from ui_helpers import (
    NAME,
    QUARTER,
    make_report,
    post_export,
    seed_client,
    sign_in,
)

ROOT = Path(__file__).resolve().parent.parent
LIBRARY = load_library()


def view_of(name: str = "A", **context_changes: Any) -> ReportView:
    context = replace(report_clients.context_for(name), **context_changes)
    return build_view(
        report_clients.snapshot_bytes(LIBRARY, name),
        LIBRARY,
        context,
        report_clients.previous_bytes(LIBRARY, name),
    )


def files_of(folder: Path) -> set[str]:
    """The names of the files below a folder that may not exist."""
    return {str(path) for path in folder.rglob("*") if path.is_file()}


def thin_view() -> ReportView:
    """A client whose evidence is too thin to rate: nothing is known."""
    snapshot = parse_snapshot(report_clients.snapshot_bytes(LIBRARY, "A"))
    controls = tuple(
        replace(item, status="unknown", quality=Fraction(0), evidence_at=None)
        for item in snapshot.controls
    )
    data = render_snapshot(replace(snapshot, controls=controls))
    return build_view(data, LIBRARY, report_clients.context_for("A"))


# --- the score line under Insufficient evidence ----------------------------


def test_the_facts_line_says_lower_bound_when_the_evidence_is_too_thin() -> None:
    view = thin_view()
    assert view.result.insufficient
    text = render_report(QBR, view).decode("utf-8")
    assert "<dt>Lower bound of the score</dt>" in text
    assert "a lower bound only" in text
    assert "<dt>Score</dt>" not in text


def test_the_facts_line_says_score_when_the_evidence_is_enough() -> None:
    text = render_report(QBR, view_of("A")).decode("utf-8")
    assert "<dt>Score</dt><dd>89.5 out of 100</dd>" in text
    assert "Lower bound of the score" not in text


# --- the sentence about a capped score -------------------------------------


def test_the_cap_sentence_names_the_control_and_keeps_its_title_apart() -> None:
    text = render_report(QBR, view_of("C")).decode("utf-8")
    assert (
        "The score of 86.6 is held at 49 because PC-ACC-02 is not protected "
        "(Every administrator uses MFA)." in text
    )
    assert "because Every administrator" not in text
    assert "MFA.)" not in text and "MFA. (" not in text


# --- control characters in names ------------------------------------------------


@pytest.mark.parametrize("character", ["\x00", "\x07", "\x1b", "\x7f"])
def test_a_control_character_is_found(character: str) -> None:
    assert control_character(f"Alder{character}Finch") == character
    assert control_character(f"Alder{character}Finch", allow_breaks=True) == character


def test_a_note_may_hold_tabs_and_line_breaks_but_a_name_may_not() -> None:
    assert control_character("one\ntwo\tthree\r") == "\n"
    assert control_character("one\ntwo\tthree\r", allow_breaks=True) is None
    assert control_character("Alder and Finch Ltd. (Réseau)") is None


def test_a_report_with_a_control_character_in_a_name_cannot_be_exported() -> None:
    view = view_of("A", client_name="Alder\x07Finch")
    assert any("contains a control character" in p for p in completeness_problems(view))
    note = view_of("A", next_quarter_plan=("Plan\x00line",))
    assert any("control character" in p for p in completeness_problems(note))
    fine = view_of("A", next_quarter_plan=("Line one\ntwo",))
    assert not any("control character" in p for p in completeness_problems(fine))


@pytest.mark.parametrize("name", ["Bad\x00Name", "Bad\x07Name"])
async def test_a_client_cannot_be_created_with_a_control_character(
    db_engine: AsyncEngine, ui_ctx: EvidenceContext, name: str
) -> None:
    factory = async_sessionmaker(db_engine, expire_on_commit=False)
    async with factory() as session, session.begin():
        with pytest.raises(ValueError, match="control character"):
            await create_client(session, ui_ctx.cipher, name)


# --- the files and the documents ------------------------------------------------


def test_every_printed_page_carries_the_disclaimer_at_its_foot() -> None:
    css = (ROOT / "app" / "reports" / "print.css").read_text(encoding="utf-8")
    reports = " ".join(
        (ROOT / "docs" / "reports.md").read_text(encoding="utf-8").split()
    )
    # The foot of every sheet is a page-margin box: the content never runs under it,
    # and the footers of the sections are for the screen only.
    assert "@bottom-left {" in css and "@bottom-right {" in css
    assert re.search(r"\.page-footer \{\s*display: none;", css)
    assert "foot of every printed page" in (
        ROOT / "app" / "reports" / "disclaimer.py"
    ).read_text(encoding="utf-8")
    assert "every printed page carries the disclaimer" in reports
    html = render_report(QBR, view_of()).decode("utf-8")
    printed = html.split('<style media="print">', 1)[1].split("</style>", 1)[0]
    footer = re.search(r"@bottom-left \{\s*content: (\"[^\n]*\");", printed)
    assert footer is not None
    expected = f"{DISCLAIMER}\\A {GENERATED_WITH}"
    assert footer.group(1) == f'"{expected}"'


def test_the_running_footer_escapes_what_a_css_string_cannot_hold() -> None:
    assert running_footer().startswith('"Prepared by the provider named on the cover')
    assert running_footer().endswith('\\A Generated with revrook"')
    assert "\n" not in running_footer()


def test_the_documents_make_no_pyphen_statement_and_keep_the_pdf_facts() -> None:
    for name in ("reports.md", "licences.md"):
        text = (ROOT / "docs" / name).read_text(encoding="utf-8")
        assert "Pyphen" not in text, name
        assert "gates failed" not in text, name
    reports = (ROOT / "docs" / "reports.md").read_text(encoding="utf-8")
    assert "## The PDF of a report" in reports
    assert "chromium-headless-shell" in reports
    assert "licences.md#system-packages-of-the-image" in reports
    assert not (ROOT / "docs" / "pdf-spike.md").exists()


def test_markupsafe_is_a_direct_dependency_with_a_row_in_the_licence_table() -> None:
    names = re.findall(
        r"^([A-Za-z0-9_.-]+)",
        (ROOT / "requirements.in").read_text(encoding="utf-8"),
        re.MULTILINE,
    )
    assert "markupsafe" in [name.lower() for name in names]
    licences = (ROOT / "docs" / "licences.md").read_text(encoding="utf-8")
    assert "| markupsafe |" in licences
    assert "markupsafe==" in (ROOT / "requirements.txt").read_text(encoding="utf-8")


def test_no_pdf_measurement_remains_and_the_workflow_set_is_known() -> None:
    reports_script = (ROOT / "scripts" / "e2e" / "reports.sh").read_text(
        encoding="utf-8"
    )
    assert "RUN_PDF_SPIKE" not in reports_script
    assert not (ROOT / "scripts" / "pdf-spike").exists()
    workflows = sorted(
        path.name for path in (ROOT / ".github" / "workflows").glob("*.yml")
    )
    assert workflows == [
        "ci.yml",
        "promote-stage.yml",
        "release.yml",
    ]


# --- ownership of an export (IDOR) --------------------------------------------------


async def test_an_export_is_only_read_for_the_client_it_belongs_to(
    db_engine: AsyncEngine, ui_ctx: EvidenceContext
) -> None:
    mine = await create_test_client(db_engine, ui_ctx, "Mine Ltd")
    other = await create_test_client(db_engine, ui_ctx, "Other Ltd")
    factory = async_sessionmaker(db_engine, expire_on_commit=False)
    async with factory() as session, session.begin():
        record, data = await export_report(
            session, ui_ctx.files, view_of(), QBR, client_id=mine
        )
    async with factory() as session:
        again, copy = await read_export(session, ui_ctx.files, mine, record.id)
        assert copy == data and again.id == record.id
        with pytest.raises(ExportNotFoundError, match="for this client"):
            await read_export(session, ui_ctx.files, other, record.id)


async def test_the_download_of_another_clients_export_is_a_404(
    ui_browser: httpx.AsyncClient, db_engine: AsyncEngine, ui_ctx: EvidenceContext
) -> None:
    csrf = await sign_in(ui_browser, db_engine)
    mine = await seed_client(db_engine, ui_ctx)
    other = await seed_client(db_engine, ui_ctx, "Other Client Ltd")
    report = await make_report(ui_browser, csrf, mine)
    exported = await post_export(ui_browser, csrf, report, "qbr")
    assert exported.status_code == 303
    export_id = exported.headers["location"].rsplit("=", 1)[1]
    own = await ui_browser.get(f"/clients/{mine}/exports/{export_id}/download")
    assert own.status_code == 200
    stolen = await ui_browser.get(f"/clients/{other}/exports/{export_id}/download")
    assert stolen.status_code == 404
    assert NAME not in stolen.text


# --- an export under a concurrent delete leaves no file without a row ---------------


async def test_an_export_waits_for_a_delete_and_then_leaves_no_file(
    db_engine: AsyncEngine, ui_ctx: EvidenceContext
) -> None:
    client_id = await create_test_client(db_engine, ui_ctx, "Vanishing Ltd")
    factory = async_sessionmaker(db_engine, expire_on_commit=False)

    async def export() -> None:
        async with factory() as session, session.begin():
            await export_report(
                session, ui_ctx.files, view_of(), QBR, client_id=client_id
            )

    async with factory() as deleting, deleting.begin():
        await lock_client(deleting, client_id)
        racing = asyncio.create_task(export())
        await asyncio.sleep(0.5)
        assert not racing.done(), "the export did not wait for the client's lock"
        await deleting.execute(delete(Client).where(Client.id == client_id))
    with pytest.raises(ClientNotFoundError):
        await racing
    assert not ui_ctx.files.client_dir(client_id).exists()


# --- the refusals are 4xx, never 500 ------------------------------------------------


async def test_an_export_that_claims_too_much_is_a_422_with_every_problem(
    ui_browser: httpx.AsyncClient, db_engine: AsyncEngine, ui_ctx: EvidenceContext
) -> None:
    csrf = await sign_in(ui_browser, db_engine)
    client_id = await seed_client(db_engine, ui_ctx)
    report = await make_report(ui_browser, csrf, client_id, msp=False)
    before = files_of(ui_ctx.files.client_dir(client_id))
    page = await ui_browser.get(report)
    assert page.status_code == 200 and "to fix first" in page.text
    refused = await post_export(ui_browser, csrf, report, "qbr")
    assert refused.status_code == 422
    assert "cannot be exported yet" in refused.text
    assert "the name of your business is not set" in refused.text
    # The problems are listed, so the page asks to fix what is listed.
    assert '<ul class="rv-problem-details">' in refused.text
    assert "Fix what is listed, then try again." in refused.text
    history = await ui_browser.get(f"/clients/{client_id}/exports")
    assert "Nothing has been exported" in history.text
    assert files_of(ui_ctx.files.client_dir(client_id)) == before


@pytest.mark.parametrize(
    "error", [ReportError("the snapshot is unreadable"), ValueError("odd")]
)
async def test_a_report_or_value_error_is_a_422(
    ui_browser: httpx.AsyncClient,
    db_engine: AsyncEngine,
    ui_ctx: EvidenceContext,
    monkeypatch: pytest.MonkeyPatch,
    error: Exception,
) -> None:
    csrf = await sign_in(ui_browser, db_engine)
    client_id = await seed_client(db_engine, ui_ctx)
    report = await make_report(ui_browser, csrf, client_id)

    async def broken(*args: Any, **kwargs: Any) -> ReportView:
        raise error

    monkeypatch.setattr(ui_reports, "build_report_view", broken)
    assert (await ui_browser.get(report)).status_code == 422
    assert (await ui_browser.get(f"{report}/preview/qbr")).status_code == 422
    assert (await post_export(ui_browser, csrf, report, "qbr")).status_code == 422


async def test_a_damaged_copy_is_a_409_and_a_missing_one_too(
    ui_browser: httpx.AsyncClient, db_engine: AsyncEngine, ui_ctx: EvidenceContext
) -> None:
    csrf = await sign_in(ui_browser, db_engine)
    client_id = await seed_client(db_engine, ui_ctx)
    await ui_browser.post(
        "/settings", data={"csrf_token": csrf, "msp_name": "Synthetic MSP Ltd"}
    )
    report = await make_report(ui_browser, csrf, client_id)
    exported = await post_export(ui_browser, csrf, report, "qbr")
    export_id = exported.headers["location"].rsplit("=", 1)[1]
    async with async_sessionmaker(db_engine)() as session:
        row = await session.get(ReportExport, int(export_id))
    assert row is not None
    stored = ui_ctx.files.root / row.storage_key
    stored.write_bytes(stored.read_bytes() + b"<!-- changed -->")
    address = f"/clients/{client_id}/exports/{export_id}/download"
    damaged = await ui_browser.get(address)
    assert damaged.status_code == 409 and "does not match" in damaged.text
    assert b"changed" not in damaged.content
    stored.unlink()
    gone = await ui_browser.get(address)
    assert gone.status_code == 409 and "missing" in gone.text


async def test_an_unknown_report_kind_is_refused_with_a_4xx(
    ui_browser: httpx.AsyncClient, db_engine: AsyncEngine, ui_ctx: EvidenceContext
) -> None:
    csrf = await sign_in(ui_browser, db_engine)
    client_id = await seed_client(db_engine, ui_ctx)
    report = await make_report(ui_browser, csrf, client_id)
    assert (await post_export(ui_browser, csrf, report, "deck")).status_code == 422
    assert (await post_export(ui_browser, csrf, report, "")).status_code == 422
    assert (await ui_browser.get(f"{report}/preview/deck")).status_code == 404
    bad_period = await ui_browser.post(
        f"/clients/{client_id}/reports/snapshot",
        data={"csrf_token": csrf, "period_start": QUARTER[1], "period_end": QUARTER[0]},
    )
    assert bad_period.status_code == 422


# --- an export that was read but does not decide a control -------------------------


def _undecided_view(observed: Mapping[str, str], controls: Sequence[str]) -> Any:
    """Client A with `controls` unknown on an export read three days before the
    pack date and still current, with the sentences `observed` kept for them."""
    library = load_library()
    snapshot = report_clients.inputs(library, "A", report_clients.AS_OF)
    read_at = report_clients.AS_OF - timedelta(days=3)
    changed = tuple(
        # As the engine stores an unknown result: no quality, the export's date.
        replace(item, status="unknown", quality=Fraction(0), evidence_at=read_at)
        if item.control_id in controls
        else item
        for item in snapshot.controls
    )
    context = replace(report_clients.context_for("A"), observed=dict(observed))
    return build_view(
        render_snapshot(replace(snapshot, controls=changed)), library, context
    )


UNDECIDED = ("PC-ACC-03", "PC-ACC-04")
NO_READING = {key: NO_DEFAULTS_READING for key in UNDECIDED}
# Unknowns with a dated, current export for other causes: nothing of the kind to
# check (EMPTY_POPULATION) and a lookup that failed (LOOKUP_FAILED). A newer export
# can decide them, so they keep waiting for it.
OTHER_UNKNOWNS = {
    "PC-BCK-01": "The backup export lists no job to check.",
    "PC-EML-01": "A lookup failed, so nothing is claimed.",
}


def _unchecked_page(html: str) -> str:
    return html.split('id="unchecked"', 1)[1].split("</section>", 1)[0]


def _waiting_table(html: str) -> str:
    return (
        _unchecked_page(html)
        .split('id="unchecked-caption"', 1)[1]
        .split("</table>", 1)[0]
    )


def _appendix_row(html: str, control: str) -> str:
    domain = control.split("-")[1].lower()
    appendix = html.split(f'id="appendix-{domain}"', 1)[1]
    return appendix.split(f'<p class="note">{control}', 1)[1].split("</tr>", 1)[0]


def test_the_qbr_names_a_read_export_and_why_it_does_not_decide() -> None:
    html = render_report(QBR, _undecided_view(NO_READING, UNDECIDED)).decode("utf-8")
    unchecked = _unchecked_page(html)
    # Not listed as waiting for the export that was already read ...
    if 'id="unchecked-caption"' in unchecked:
        assert all(control not in _waiting_table(html) for control in UNDECIDED)
    # ... but as read, with the date of the export and the reason.
    undecided = unchecked.split('id="undecided-caption"', 1)[1].split("</table>")[0]
    for control in UNDECIDED:
        assert control in undecided
    assert undecided.count(NO_DEFAULTS_READING) == len(UNDECIDED)
    read_on = (report_clients.AS_OF - timedelta(days=3)).astimezone(UTC).date()
    assert read_on.isoformat() in undecided
    # The appendix gives the date, the type and the reason, not "No evidence".
    for control in UNDECIDED:
        row = _appendix_row(html, control)
        assert f"Not checked: {NO_DEFAULTS_READING}" in row
        assert "<td>Automatic export</td>" in row
        assert "No evidence" not in row and "No date" not in row
        assert "Other evidence" not in row


def test_the_insurance_pack_names_a_read_export_and_why() -> None:
    view = _undecided_view(NO_READING, UNDECIDED)
    html = render_report("insurance", view).decode("utf-8")
    for control in UNDECIDED:
        row = html.split(f'<p class="note">{control}</p>', 1)[1].split("</tr>", 1)[0]
        assert f"Not checked: {NO_DEFAULTS_READING}" in row
        assert "<td>Automatic export</td>" in row
        assert "No evidence" not in row and "No date" not in row
        assert "Other evidence" not in row


@pytest.mark.parametrize(
    ("observed", "controls"),
    [({}, UNDECIDED), (OTHER_UNKNOWNS, tuple(OTHER_UNKNOWNS))],
    ids=["no-kept-sentence", "empty-population-and-lookup-failed"],
)
def test_other_unknowns_with_a_dated_export_still_wait_for_it(
    observed: Mapping[str, str], controls: Sequence[str]
) -> None:
    # Only a cause the check named itself takes a control out of the waiting table:
    # a snapshot without kept sentences, an empty population or a failed lookup
    # stay where they were, with no "Not checked:" note.
    view = _undecided_view(observed, controls)
    assert not any(row.read_undecided for row in view.rows)
    for kind in (QBR, "insurance"):
        html = render_report(kind, view).decode("utf-8")
        assert "Not checked: " not in html
        assert 'id="undecided-caption"' not in html
    html = render_report(QBR, view).decode("utf-8")
    table = _waiting_table(html)
    assert all(control in table for control in controls)
    listed = {control for item in waiting_of(view) for control in item.control_ids}
    assert set(controls) <= listed


def test_a_control_without_evidence_still_waits_for_its_export() -> None:
    # The control client A has no evidence for keeps its place under the export it
    # waits for; the two read but undecided controls are not there.
    view = _undecided_view(NO_READING, UNDECIDED)
    rows = {row.control_id: row for row in view.rows}
    assert all(rows[control].read_undecided for control in UNDECIDED)
    waiting = [row for row in view.rows if row.label.key == "not-checked"]
    others = [row for row in waiting if row.control_id not in UNDECIDED]
    assert others and not any(row.read_undecided for row in others)
    listed = {control for item in waiting_of(view) for control in item.control_ids}
    assert {row.control_id for row in others} <= listed
    assert not listed & set(UNDECIDED)


def test_the_control_page_gives_no_generic_cause_when_the_detail_says_it() -> None:
    assert reason_text("licence_or_scope", NO_DEFAULTS_READING) == ""
    assert reason_text("licence_or_scope", "No device matches the lifecycle table.")
