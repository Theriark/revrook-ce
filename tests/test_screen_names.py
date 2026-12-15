"""One name for one thing on the screens: the cards, columns, views, schedules and
sources each page names, the plurals of its counts, and what the glossary and the
score legend say about manual evidence."""

import re
from pathlib import Path

from app.reports.disclaimer import DISCLAIMER
from app.system import ScheduleLine
from app.ui.auth import templates
from app.ui.brand import ASSET_FILES, STATIC_DIR
from app.ui.drivers import EVIDENCE_TYPE

ROOT = Path(__file__).resolve().parent.parent
TEMPLATES = ROOT / "app" / "ui" / "templates"


def template(name: str) -> str:
    return (TEMPLATES / name).read_text(encoding="utf-8")


def line_of(name: str, needle: str) -> str:
    """The one line of a template that holds `needle`."""
    found = [line for line in template(name).splitlines() if needle in line]
    assert len(found) == 1, (name, needle, found)
    return found[0]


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


# --- Home and the client overview ----------------------------------------------------


def test_recent_changes_say_they_hold_settings_too() -> None:
    home = template("home.html")
    assert "Clients, evidence, reports and settings." in home
    assert "Clients, evidence and reports." not in home


def test_the_card_that_counts_two_statuses_is_needs_work() -> None:
    # The card counts Not protected and Needs attention, so it is not named after
    # one of them; the column of one status carries that status's full name.
    for name in ("home.html", "client_overview.html"):
        page = template(name)
        assert re.search(r'<h2 id="attention-title"[^>]*>Needs work</h2>', page), name
        assert "Nothing needs work" in page and "Nothing needs attention" not in page
        assert '<th scope="col" class="rv-numeric">Needs attention</th>' in page
        assert '<th scope="col" class="rv-numeric">Attention</th>' not in page


# --- the glossary and the score legend ------------------------------------------------


def test_the_glossary_expands_qbr_as_the_report_is_named() -> None:
    glossary = template("glossary.html")
    assert "<dd>Quarterly security review: the report" in glossary
    assert "business review" not in glossary


def test_the_glossary_explains_the_needs_work_card() -> None:
    # The card on Home and the client overview has a term of its own, beside the
    # statuses it counts, in the index and with its own address.
    glossary = template("glossary.html")
    assert '["statuses", "needs-work", "exception"]' in glossary
    assert '"needs-work": "Needs work",' in glossary
    assert '<div id="term-needs-work"><dt>Needs work</dt>' in glossary
    assert (
        "<dd>The card on Home and on the overview of a client that lists the "
        "controls whose status is Not protected or Needs attention, most urgent "
        "first" in glossary
    )
    statuses = glossary.index('<div id="term-statuses"')
    exception = glossary.index('<div id="term-exception"')
    assert statuses < glossary.index('<div id="term-needs-work"') < exception


def test_manual_evidence_is_said_to_be_recorded_and_not_scored() -> None:
    glossary = template("glossary.html")
    assert (
        "Manual artefacts and attestations are recorded, but in this version they "
        "do not count in the score." in glossary
    )
    assert "counts for the least" not in glossary
    assert "not scored in this version" in EVIDENCE_TYPE.meaning
    assert "0.9" not in EVIDENCE_TYPE.meaning and "0.6" not in EVIDENCE_TYPE.meaning


# --- the evidence page ---------------------------------------------------------------


def test_the_explorer_link_is_not_called_a_preview() -> None:
    page = template("evidence_imports.html")
    assert ">Open in Evidence Explorer</a>" in page
    assert "(preview)" not in page


def test_the_count_of_imported_items_is_singular_for_one() -> None:
    summary = templates.env.from_string(
        line_of("evidence_imports.html", "<summary>Everything imported")
    )
    assert "(1 item)" in summary.render(items=[1])
    assert "(2 items)" in summary.render(items=[1, 2])


# --- the trend chart, the checklist and the client actions --------------------------


def test_the_trend_card_words_the_90_day_range_one_way() -> None:
    chart = template("_trend_chart.html")
    assert chart.count("Choose 90 days to include older reports.") == 2
    assert "Show 90 days" not in chart


def test_the_flagged_view_has_one_name_everywhere() -> None:
    checklist = template("checklist.html")
    assert ">What changed or needs a look <span" in checklist  # the tab
    assert '<th scope="col">What changed or needs a look</th>' in checklist
    assert '<td data-label="What changed or needs a look">' in checklist
    assert "Also needs a look" not in checklist
    clients = (ROOT / "app" / "ui" / "clients.py").read_text(encoding="utf-8")
    # The client overview links to that view with a plain action label.
    assert '"text": "Review what changed or needs a look"' in clients
    assert "Open Changed or needs a look" not in clients
    assert "Review flagged controls" not in clients


# --- the profile editor, the System page and the report preview ---------------------


def test_the_cover_preview_is_named_after_the_report_it_shows() -> None:
    # The preview draws the cover of the quarterly security review, so its heading
    # names that report and not reports in general.
    settings = template("settings.html")
    head = '<p class="rv-cover-head">Cover of the quarterly security review</p>'
    assert head in settings
    assert (
        '<p class="rv-cover-sub">Quarterly security review for a client</p>' in settings
    )
    assert "Cover of a report" not in settings


def test_the_profile_editor_lists_sources_by_name_only() -> None:
    option = templates.env.from_string(
        line_of("profile_editor.html", '<option value="{{ code }}"')
    )
    shown = option.render(
        code="backup-export",
        label="Backup jobs CSV",
        source_code="",
        source_names={"backup-export": "Backup jobs export"},
    )
    assert ">Backup jobs export</option>" in shown
    assert "backup-export:" not in shown and ">backup-export" not in shown


def test_the_schedules_are_written_in_words() -> None:
    system = template("system.html")
    assert '<th scope="row">{{ line.title }}</th>' in system
    assert '<td data-label="Kind">{{ line.kind_text }}</td>' in system
    assert "{{ line.name }}" not in system and "{{ line.cron }}" not in system
    when = templates.env.from_string(line_of("system.html", 'data-label="When"'))
    weekly = schedule(
        "dns-check-client-21", "dns-check", "0 5 * * 1", "Kestrel Print Ltd"
    )
    assert when.render(line=weekly) == (
        '<td data-label="When">Mondays at 05:00 UTC</td>'
    )
    odd = schedule("night-check", "dns-check", "*/15 2-4 * * 1-5", "Kestrel Print Ltd")
    assert when.render(line=odd) == (
        '<td data-label="When"><code>*/15 2-4 * * 1-5</code></td>'
    )


def test_the_system_page_names_the_backup_guide() -> None:
    system = template("system.html")
    assert "the operations guide, docs/operations.md, section Backup." in system
    assert "the backup guide" not in system


def test_the_report_preview_carries_the_name_of_the_report() -> None:
    report = template("report.html")
    assert (
        '<p class="rv-sheet-subtitle">{{ sheet_report_name }} for '
        "{{ view.context.client_name }}</p>" in report
    )
    assert "Security review for" not in report
    assert "Security review for" not in template("settings.html")


# --- the reports package -------------------------------------------------------------


def test_the_reports_package_points_at_the_reports_guide() -> None:
    for name in ("__init__.py", "render.py"):
        text = (ROOT / "app" / "reports" / name).read_text(encoding="utf-8")
        assert "pdf-spike" not in text, name
        assert 'docs/reports.md, "The PDF of a' in text, name


def test_the_disclaimer_is_the_final_text_of_the_release() -> None:
    text = (ROOT / "app" / "reports" / "disclaimer.py").read_text(encoding="utf-8")
    assert "counsel" not in text and "draft" not in text
    assert "final for 27.0.0" in text
    # The provider on the cover speaks to its client.
    assert DISCLAIMER == (
        "Prepared by the provider named on the cover for its client, this report "
        "summarises the security settings shown by the evidence imported for that "
        "client, as of the pack date. Statuses come from automated checks of that "
        "evidence only: anything not in it was not reviewed, and items marked Not "
        "checked were not verified. Results are only as complete and accurate as that "
        "evidence. This report is not a certification, audit or attestation, does not "
        "confirm compliance with any standard or law, and is no guarantee that systems "
        "are secure or that incidents will not happen. It is not legal, insurance or "
        "financial advice. The client is responsible for its answers to an insurer, "
        "including any based on this report."
    )
    assert "Theriark" not in DISCLAIMER and "revrook" not in DISCLAIMER.lower()


# --- the served stylesheets and scripts ----------------------------------------------


def test_the_layout_stylesheet_has_a_neutral_name() -> None:
    assert (STATIC_DIR / "css/revrook-layout.css").is_file()
    assert not (STATIC_DIR / "css/revrook-retest.css").exists()
    assert "css/revrook-layout.css" in ASSET_FILES
    assert "/static/css/revrook-layout.css?v=" in template("base.html")


def test_served_comments_carry_no_build_history() -> None:
    words = re.compile(
        r"founder|retest|live acceptance|\bF[0-9]+:|Development preview", re.IGNORECASE
    )
    served = [
        path
        for path in STATIC_DIR.rglob("*")
        if path.is_file()
        and path.suffix in {".css", ".js"}
        and STATIC_DIR / "vendor" not in path.parents
    ]
    hits = [
        f"{path.name}:{number}"
        for path in served
        for number, line in enumerate(
            path.read_text(encoding="utf-8").splitlines(), start=1
        )
        if words.search(line)
    ]
    assert hits == []


def test_the_needs_work_order_is_told_in_the_same_three_steps_everywhere() -> None:
    # The list is sorted gate controls first, then Not protected before Needs
    # attention, then by weight (app/ui/dashboard.py, prioritised); the card notes
    # and the glossary say all three steps.
    order = "then Not protected before Needs attention, then by weight"
    for name in ("home.html", "client_overview.html", "glossary.html"):
        text = (TEMPLATES / name).read_text(encoding="utf-8")
        assert order in text, name
        assert "Gate controls first, then by weight" not in text, name
        assert "gate controls, then by weight" not in text, name
