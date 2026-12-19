"""Reports made before says how many reports it lists, and never more than it shows.

The list of the report builder holds at most MAX_LISTED reports. Its note gives the
number it lists: the one report, all of a few, or the newest MAX_LISTED once the
limit is reached. With no report the empty state speaks and there is no note.
"""

import re
from datetime import date, timedelta

import httpx
import pytest
from sqlalchemy.ext.asyncio import AsyncEngine

from app.evidence.service import EvidenceContext
from app.snapshots import MAX_LISTED
from ui_helpers import seed_client, sign_in

OPENS = "Each one opens as it was made."
PERIODS = (
    ("2025-10-01", "2025-12-31"),
    ("2026-01-01", "2026-03-31"),
    ("2026-04-01", "2026-06-30"),
)


def note_of(html: str) -> str | None:
    found = re.search(
        r'<p class="rv-section-note" id="made-before-note">([^<]*)</p>', html
    )
    return found.group(1) if found else None


async def make(
    ui_browser: httpx.AsyncClient, csrf: str, client_id: int, period: tuple[str, str]
) -> None:
    made = await ui_browser.post(
        f"/clients/{client_id}/reports/snapshot",
        data={"csrf_token": csrf, "period_start": period[0], "period_end": period[1]},
    )
    assert made.status_code == 303


async def test_the_note_gives_the_number_of_reports_it_lists(
    ui_browser: httpx.AsyncClient,
    db_engine: AsyncEngine,
    ui_ctx: EvidenceContext,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    csrf = await sign_in(ui_browser, db_engine)
    client_id = await seed_client(db_engine, ui_ctx)
    address = f"/clients/{client_id}/reports"

    empty = await ui_browser.get(address)
    assert empty.status_code == 200
    assert 'id="snapshots-empty"' in empty.text and note_of(empty.text) is None

    await make(ui_browser, csrf, client_id, PERIODS[0])
    one = await ui_browser.get(address)
    assert (
        note_of(one.text) == "The one report of this client. It opens as it was made."
    )

    for period in PERIODS[1:]:
        await make(ui_browser, csrf, client_id, period)
    few = await ui_browser.get(address)
    assert len(PERIODS) < MAX_LISTED
    assert note_of(few.text) == (
        f"All {len(PERIODS)} reports of this client, the newest first. {OPENS}"
    )
    assert f"{MAX_LISTED} newest" not in few.text

    # With exactly the limit every report is listed, so the note says "All".
    monkeypatch.setattr("app.snapshots.MAX_LISTED", len(PERIODS))
    exact = await ui_browser.get(address)
    assert note_of(exact.text) == (
        f"All {len(PERIODS)} reports of this client, the newest first. {OPENS}"
    )
    # One report past the limit: the list holds the newest and says so.
    monkeypatch.setattr("app.snapshots.MAX_LISTED", 2)
    capped = await ui_browser.get(address)
    assert note_of(capped.text) == (
        f"The 2 newest reports of this client, the newest first. {OPENS}"
    )
    table = capped.text.split('<table id="snapshots"', 1)[1].split("</table>", 1)[0]
    assert table.split("<tbody>", 1)[1].count("<tr>") == 2


def month(index: int) -> tuple[str, str]:
    """The period of the month `index` months after January 2024."""
    year, month0 = divmod(index, 12)
    start = date(2024 + year, month0 + 1, 1)
    end = date(start.year + start.month // 12, start.month % 12 + 1, 1)
    return start.isoformat(), (end - timedelta(days=1)).isoformat()


async def test_exactly_max_listed_reports_are_all_listed_and_one_more_is_not(
    ui_browser: httpx.AsyncClient,
    db_engine: AsyncEngine,
    ui_ctx: EvidenceContext,
) -> None:
    csrf = await sign_in(ui_browser, db_engine)
    client_id = await seed_client(db_engine, ui_ctx)
    address = f"/clients/{client_id}/reports"
    for index in range(MAX_LISTED):
        await make(ui_browser, csrf, client_id, month(index))
    exact = await ui_browser.get(address)
    assert note_of(exact.text) == (
        f"All {MAX_LISTED} reports of this client, the newest first. {OPENS}"
    )
    assert "newest reports" not in (note_of(exact.text) or "")

    await make(ui_browser, csrf, client_id, month(MAX_LISTED))
    more = await ui_browser.get(address)
    assert note_of(more.text) == (
        f"The {MAX_LISTED} newest reports of this client, the newest first. {OPENS}"
    )
    table = more.text.split('<table id="snapshots"', 1)[1].split("</table>", 1)[0]
    assert table.split("<tbody>", 1)[1].count("<tr>") == MAX_LISTED
