"""The view models of the client pages: checklist rows, filter, sources, period."""

from dataclasses import replace
from datetime import UTC, date, datetime, timedelta
from decimal import Decimal

import pytest

from app.checks.library import load_library
from app.checks.model import ControlResult
from app.evidence.assurance import Assurance
from app.evidence.expiry import Freshness
from app.evidence.service import EvidenceView
from app.reports.status import NOT_APPLICABLE, PROTECTED
from app.reports.topics import TOPICS
from app.reports.view import (
    EVIDENCE_CURRENT,
    EVIDENCE_EXPIRED,
    EVIDENCE_EXPIRING,
    ReportView,
    build_view,
)
from app.ui.common import FormError, last_quarter, read_period, sentence
from app.ui.viewmodels import (
    ALL_CURRENT,
    CURRENT,
    EXCEPTION_FLAG,
    EXPIRED,
    EXPIRED_FLAG,
    EXPIRING_FLAG,
    MISSING,
    NOT_ASSIGNED,
    NOT_MEASURED,
    STALE,
    checklist_rows,
    control_sources,
    count_rules,
    coverage_text,
    evidence_facts,
    flags_of,
    item_state,
    only_flagged,
    read_earlier,
    reason_text,
    refresh_list,
    source_max_ages,
    source_rows,
)
from tools import report_clients

LIBRARY = load_library()
NOW = datetime(2026, 10, 17, 12, 0, tzinfo=UTC)


def view_of(name: str) -> ReportView:
    return build_view(
        report_clients.snapshot_bytes(LIBRARY, name),
        LIBRARY,
        report_clients.context_for(name),
        report_clients.previous_bytes(LIBRARY, name),
    )


def result(numerator: int | None, denominator: int | None) -> ControlResult:
    return ControlResult(
        control_id="PC-ACC-01",
        status="pass",
        reason=None,
        detail="",
        numerator=numerator,
        denominator=denominator,
        quality=Decimal(1),
        assurance="automatic-export",
        evidence_at=NOW,
        age_days=0,
        max_age_days=35,
        stale=False,
    )


def evidence_view(
    code: str, days_old: int, freshness: Freshness, assurance: Assurance
) -> EvidenceView:
    captured = NOW - timedelta(days=days_old)
    return EvidenceView(
        item_id=days_old,
        source_code=code,
        assurance=assurance,
        captured_at=captured,
        expires_at=captured + timedelta(days=35),
        freshness=freshness,
        revisions=1,
        files_kept=0,
        sha256="ab" * 32,
        size_bytes=10,
    )


def export_view(code: str, days_old: int, freshness: Freshness) -> EvidenceView:
    return evidence_view(code, days_old, freshness, Assurance.AUTOMATIC_EXPORT)


@pytest.mark.parametrize("name", ["A", "B", "C"])
def test_a_row_is_changed_when_its_label_differs_from_the_earlier_report(
    name: str,
) -> None:
    view = view_of(name)
    earlier_name = report_clients.EARLIER[name]
    if earlier_name is None:
        rows = checklist_rows(view, {}, None, {}, set())
        assert not any(item.changed for item in rows)
        return
    data = report_clients.previous_bytes(LIBRARY, name)
    assert data is not None
    earlier_context = report_clients.context_for(earlier_name)
    earlier_view = build_view(data, LIBRARY, earlier_context)
    before = {row.control_id: row.label for row in earlier_view.rows}
    rows = checklist_rows(view, {}, read_earlier(data), {}, set())
    expected = set()
    for row in view.rows:
        if before[row.control_id] != row.label:
            expected.add(row.control_id)
    changed = {item.row.control_id for item in rows if item.changed}
    assert changed == expected
    assert 0 < len(changed) < len(rows)
    for item in rows:
        if item.changed:
            assert item.changed_from == before[item.row.control_id]
            assert item.changed_from != item.row.label


def test_without_an_earlier_report_no_row_is_changed() -> None:
    rows = checklist_rows(view_of("B"), {}, None, {}, set())
    assert len(rows) == len(LIBRARY.controls)
    assert not any(item.changed for item in rows)
    assert read_earlier(None) is None
    assert read_earlier(b"not a snapshot") is None


@pytest.mark.parametrize("name", ["A", "B", "C"])
def test_the_filter_keeps_exactly_the_rows_that_changed_or_need_a_look(
    name: str,
) -> None:
    view = view_of(name)
    earlier = read_earlier(report_clients.previous_bytes(LIBRARY, name))
    rows = checklist_rows(view, {}, earlier, {}, set())
    kept = only_flagged(rows)
    assert kept == [item for item in rows if item.changed or item.flagged]
    kept_ids = {item.row.control_id for item in kept}
    for item in rows:
        if item.row.control_id in kept_ids:
            continue
        # A row that is dropped is protected (or not applicable), with evidence
        # that is current, and it did not change.
        assert item.row.label in (PROTECTED, NOT_APPLICABLE)
        assert item.row.evidence_state in (EVIDENCE_CURRENT, "No dated evidence")
        assert not item.changed and not item.reasons


def test_client_a_has_rows_the_filter_drops() -> None:
    rows = checklist_rows(view_of("A"), {}, None, {}, set())
    kept = only_flagged(rows)
    assert 0 < len(kept) < len(rows)
    assert any(item.row.label == PROTECTED for item in rows if item not in kept)


def test_an_open_exception_or_old_evidence_flags_a_row() -> None:
    protected = next(item for item in view_of("A").rows if item.label == PROTECTED)
    current = replace(protected, evidence_state=EVIDENCE_CURRENT)
    assert flags_of(current, False) == ()
    assert flags_of(current, True) == (EXCEPTION_FLAG,)
    expired = replace(protected, evidence_state=EVIDENCE_EXPIRED)
    assert flags_of(expired, False) == (EXPIRED_FLAG,)
    expiring = replace(protected, evidence_state=EVIDENCE_EXPIRING)
    assert flags_of(expiring, True) == (EXPIRING_FLAG, EXCEPTION_FLAG)


def test_a_row_that_is_not_protected_says_why_in_words() -> None:
    rows = checklist_rows(view_of("B"), {}, None, {}, set())
    texts = {"Needs attention", "Not protected", "Not checked"}
    for item in rows:
        if item.row.label.text in texts:
            assert item.row.label.text in item.reasons


def test_the_owner_comes_from_the_topic_of_the_control() -> None:
    topic = TOPICS[0]
    rows = checklist_rows(view_of("A"), {}, None, {topic.key: "Sam"}, set())
    by_id = {item.row.control_id: item for item in rows}
    for control_id in topic.control_ids:
        assert by_id[control_id].owner == "Sam"
    other = next(item for item in rows if item.row.control_id not in topic.control_ids)
    assert other.owner == NOT_ASSIGNED


def test_the_exception_flag_is_set_for_the_controls_that_have_one() -> None:
    rows = checklist_rows(view_of("A"), {}, None, {}, {"PC-ACC-01"})
    by_id = {item.row.control_id: item for item in rows}
    assert EXCEPTION_FLAG in by_id["PC-ACC-01"].reasons
    assert EXCEPTION_FLAG not in by_id["PC-ACC-02"].reasons


def test_coverage_is_written_as_what_passes_of_the_whole() -> None:
    assert coverage_text(result(9, 10)) == "9 of 10 pass"
    assert coverage_text(result(1, 3)) == "1 of 3 pass"
    assert coverage_text(result(0, 4)) == "0 of 4 pass"
    assert coverage_text(result(None, None)) == NOT_MEASURED
    assert coverage_text(result(0, 0)) == NOT_MEASURED
    assert coverage_text(None) == NOT_MEASURED
    # A count rule stores the problems: PC-ACC-02 with no administrator lacking MFA
    # is Protected and reads "1 of 1 pass", the same form as every other rule.
    assert coverage_text(result(0, 1), counts_problems=True) == "1 of 1 pass"
    assert coverage_text(result(3, 10), counts_problems=True) == "7 of 10 pass"
    assert coverage_text(result(None, None), counts_problems=True) == NOT_MEASURED
    assert {"PC-ACC-02", "PC-NET-02", "PC-EML-06", "PC-GOV-04"} <= count_rules(LIBRARY)
    assert "PC-ACC-01" not in count_rules(LIBRARY)
    # State rules that store problems too: no device past support reads "8 of 8 pass".
    assert {"PC-DEV-03", "PC-EML-05"} <= count_rules(LIBRARY)


def test_a_reason_is_put_into_words() -> None:
    assert reason_text(None) == ""
    assert "no such field" in reason_text("licence_or_scope")
    assert reason_text("something_new") == "something_new"


def test_sources_are_listed_by_name_and_the_oldest_export_is_refreshed_first() -> None:
    views = [
        export_view("device-inventory", 2, Freshness.CURRENT),
        export_view("network-export", 50, Freshness.STALE),
        export_view("backup-export", 100, Freshness.EXPIRED),
        export_view("backup-export", 120, Freshness.EXPIRED),
        evidence_view("training-csv", 1, Freshness.CURRENT, Assurance.ATTESTATION),
    ]
    wanted = ["backup-export", "device-inventory", "dns-check", "network-export"]
    rows = source_rows(views, wanted)
    assert [row.code for row in rows] == [
        "backup-export",
        "device-inventory",
        "network-export",
        "dns-check",
    ]
    by_code = {row.code: row for row in rows}
    assert by_code["device-inventory"].state == CURRENT
    assert by_code["device-inventory"].refresh is None
    assert by_code["network-export"].state == STALE
    assert by_code["backup-export"].state == EXPIRED
    assert by_code["backup-export"].exports == 2
    assert by_code["backup-export"].captured_at == NOW - timedelta(days=100)
    assert by_code["dns-check"].state == MISSING
    assert by_code["dns-check"].captured_at is None
    assert "training-csv" not in by_code
    refresh = refresh_list(rows)
    assert [row.code for row in refresh] == [
        "backup-export",
        "network-export",
        "dns-check",
    ]
    assert all(row.refresh for row in refresh)
    dns_refresh = by_code["dns-check"].refresh
    assert dns_refresh is not None and "public DNS check" in dns_refresh
    # A source never imported asks for its first export, not to export it again.
    assert dns_refresh.startswith("Not imported yet.")
    backup_refresh = by_code["backup-export"].refresh
    assert backup_refresh is not None and backup_refresh.startswith("Export it again")
    (file_row,) = source_rows([], ["backup-export"])
    assert file_row.refresh == (
        "Not imported yet. Export it from the source system and import it on "
        "Import evidence."
    )


def test_a_source_is_measured_by_the_strictest_control_that_reads_it() -> None:
    # The device export feeds controls with a 7-day maximum age: at 19 days the
    # store's 35 days call it current, the checklist calls it expired. The page now
    # says what the checklist says, and the stale-after date moves with it.
    ages = source_max_ages(LIBRARY)
    assert ages["device-inventory"] == 7 and ages["entra-registration"] == 35
    assert ages["dns-check"] == 35
    views = [export_view("device-inventory", 19, Freshness.CURRENT)]
    (old,) = source_rows(views, [])
    assert old.state == CURRENT
    (row,) = source_rows(views, [], ages, NOW)
    assert row.state == EXPIRED and row.refresh is not None
    assert row.expires_at == views[0].captured_at + timedelta(days=7)
    (fresh,) = source_rows(
        [export_view("device-inventory", 3, Freshness.CURRENT)], [], ages, NOW
    )
    assert fresh.state == CURRENT


def test_an_item_of_the_list_is_measured_like_its_source_row() -> None:
    ages = source_max_ages(LIBRARY)
    device = export_view("device-inventory", 19, Freshness.CURRENT)
    assert item_state(device, ages, NOW) == EXPIRED
    entra = export_view("entra-registration", 19, Freshness.CURRENT)
    assert item_state(entra, ages, NOW) == CURRENT
    manual = evidence_view("leavers-csv", 19, Freshness.STALE, Assurance.ATTESTATION)
    assert item_state(manual, ages, NOW) == STALE


def test_the_mail_controls_read_the_dns_check_and_internal_sources_stay_hidden() -> (
    None
):
    reads = control_sources(LIBRARY)
    assert "dns-check" in reads["PC-EML-01"] and "dns-check" in reads["PC-EML-03"]
    assert set(reads["PC-EML-02"]) == {"dns-check", "exchange-export"}
    views = [export_view("reference-csv", 1, Freshness.CURRENT)]
    assert source_rows(views, ["reference-csv"]) == []


def test_a_source_that_is_not_wanted_is_still_listed_when_it_was_imported() -> None:
    views = [
        evidence_view("leavers-csv", 3, Freshness.CURRENT, Assurance.AUTOMATIC_EXPORT)
    ]
    rows = source_rows(views, [])
    assert [(row.code, row.name) for row in rows] == [("leavers-csv", "Leavers list")]
    assert refresh_list(rows) == []


def test_the_items_count_is_the_set_everything_imported_lists() -> None:
    views = [
        export_view("device-inventory", 2, Freshness.CURRENT),
        export_view("dns-check", 3, Freshness.CURRENT),
        export_view("reference-csv", 4, Freshness.CURRENT),
    ]
    facts = evidence_facts(source_rows(views, ["device-inventory", "dns-check"]), views)
    # A DNS check result is listed and counted; the internal test source is neither.
    assert facts.items == 2
    only_internal = [export_view("reference-csv", 4, Freshness.CURRENT)]
    nothing = evidence_facts(source_rows(only_internal, []), only_internal)
    assert nothing.items == 0
    assert nothing.label.text == "No evidence yet"


def test_the_evidence_verdict_counts_the_sources_and_names_the_worst_state() -> None:
    views = [
        export_view("device-inventory", 2, Freshness.CURRENT),
        export_view("network-export", 50, Freshness.STALE),
        export_view("backup-export", 100, Freshness.EXPIRED),
        evidence_view("training-csv", 1, Freshness.CURRENT, Assurance.ATTESTATION),
    ]
    wanted = ["backup-export", "device-inventory", "dns-check", "network-export"]
    facts = evidence_facts(source_rows(views, wanted), views)
    assert (facts.sources, facts.current, facts.to_refresh) == (4, 1, 2)
    assert facts.not_imported == 1
    assert facts.items == 4
    assert facts.label.key == "not-protected" and facts.label.icon == "cross"
    assert facts.label.text == "1 stale, 1 expired, 1 not imported"

    stale = [export_view("network-export", 50, Freshness.STALE)]
    facts = evidence_facts(source_rows(stale, []), stale)
    assert facts.label.key == "needs-attention" and facts.label.icon == "alert"
    assert facts.label.text == "1 stale"
    assert (facts.sources, facts.current, facts.to_refresh) == (1, 0, 1)
    assert facts.items == 1

    current = [export_view("device-inventory", 2, Freshness.CURRENT)]
    facts = evidence_facts(source_rows(current, ["device-inventory"]), current)
    assert facts.label == ALL_CURRENT
    assert (facts.sources, facts.current, facts.to_refresh) == (1, 1, 0)

    nothing = evidence_facts(source_rows([], ["dns-check"]), [])
    assert nothing.label.key == "not-checked"
    assert nothing.label.text == "No evidence yet"
    assert (nothing.sources, nothing.current, nothing.to_refresh) == (1, 0, 0)
    assert nothing.not_imported == 1
    assert nothing.items == 0


@pytest.mark.parametrize(
    ("today", "expected"),
    [
        (date(2026, 10, 17), (date(2026, 7, 1), date(2026, 9, 30))),
        (date(2026, 10, 1), (date(2026, 7, 1), date(2026, 9, 30))),
        (date(2026, 1, 15), (date(2025, 10, 1), date(2025, 12, 31))),
        (date(2026, 3, 31), (date(2025, 10, 1), date(2025, 12, 31))),
        (date(2026, 4, 1), (date(2026, 1, 1), date(2026, 3, 31))),
        (date(2026, 12, 31), (date(2026, 7, 1), date(2026, 9, 30))),
    ],
)
def test_the_default_period_is_the_last_full_quarter(
    today: date, expected: tuple[date, date]
) -> None:
    assert last_quarter(today) == expected
    assert read_period("", "", today) == expected


def test_a_period_is_read_and_checked() -> None:
    today = date(2026, 10, 17)
    assert read_period("2026-08-01", "2026-09-30", today) == (
        date(2026, 8, 1),
        date(2026, 9, 30),
    )
    assert read_period("2026-08-01", "", today) == (date(2026, 8, 1), date(2026, 9, 30))
    assert read_period("2026-10-17", "2026-10-17", today)[1] == today


@pytest.mark.parametrize(
    ("start", "end", "message"),
    [
        ("2026-09-30", "2026-07-01", "ends before it starts"),
        ("2026-07-01", "2026-10-18", "cannot end in the future"),
        (
            "2025-01-01",
            "2026-10-17",
            "at most 401 days, counting the first and the last day",
        ),
        ("yesterday", "", "start of the period must be a date"),
        ("", "30/09/2026", "end of the period must be a date"),
    ],
)
def test_a_bad_period_is_refused_with_a_422(start: str, end: str, message: str) -> None:
    with pytest.raises(FormError, match=message) as caught:
        read_period(start, end, date(2026, 10, 17))
    assert caught.value.status_code == 422


def test_the_longest_period_is_401_days_counting_the_first_and_the_last() -> None:
    today = date(2026, 10, 17)
    start = date(2025, 9, 12)
    assert (today - start).days + 1 == 401
    assert read_period(start.isoformat(), today.isoformat(), today) == (start, today)
    with pytest.raises(FormError, match="at most 401 days"):
        read_period("2025-09-11", today.isoformat(), today)


@pytest.mark.parametrize(
    ("text", "expected"),
    [
        ("name must be 1 to 200 characters", "Name must be 1 to 200 characters."),
        ("Already a sentence.", "Already a sentence."),
        ("  spaced  ", "Spaced."),
        ("", ""),
    ],
)
def test_a_message_starts_with_a_capital_and_ends_with_a_full_stop(
    text: str, expected: str
) -> None:
    assert sentence(text) == expected
