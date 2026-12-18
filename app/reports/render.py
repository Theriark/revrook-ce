"""The HTML of the two reports, from a `ReportView` and the Jinja2 templates.

HTML is the shipping format (docs/reports.md, "The PDF of a report"): one file
with its stylesheet inlined, a print stylesheet for "Save as PDF" from a browser,
inline SVG charts with a table of the same numbers, and the disclaimer in the
footer of every section (a page of the HTML) and in full on the last. Every text
that came from a person (names, reasons, notes) goes through Jinja2 autoescape, so a
hostile client name or exception text is printed as text.

The typeface of the interface (Inter, app/static/vendor/inter) travels inside the
file as a data: font, since a report is opened far from the installation: it adds
about 97 KB to every report and is the one `url(` of the file.

The output depends on the view alone: no clock, no random value, no dictionary
order that is not fixed. The same view is the same bytes.
"""

import base64
import functools
import re
from dataclasses import dataclass
from datetime import date, datetime
from pathlib import Path

from jinja2 import Environment, FileSystemLoader, StrictUndefined
from markupsafe import Markup

from app.reports.advice import NEXT_STEPS, REFRESH_EVIDENCE
from app.reports.charts import Bar, bar_chart, score_dial, status_bar
from app.reports.disclaimer import DISCLAIMER, GENERATED_WITH
from app.reports.status import NOT_APPLICABLE, NOT_CHECKED, NOT_PROTECTED
from app.reports.topics import TOPICS
from app.reports.view import (
    EVIDENCE_CURRENT,
    EVIDENCE_EXPIRED,
    EVIDENCE_EXPIRING,
    EVIDENCE_NONE,
    NOT_ENTERED,
    ControlRow,
    Finding,
    ReportView,
    iso_date,
)
from app.scoring.display import format_fixed, headline, percent
from app.scoring.model import (
    GATE_EXPIRED,
    GATE_FAIL,
    GATE_PARTIAL,
    GATE_STALE,
    GATE_UNKNOWN,
)

HERE = Path(__file__).resolve().parent
QBR = "qbr"
INSURANCE = "insurance"
KINDS = (QBR, INSURANCE)
REPORT_NAMES = {
    QBR: "Quarterly security review",
    INSURANCE: "Cyber insurance evidence pack",
}
EXPIRING_SHOWN = 12
CAP_REASONS = {
    GATE_FAIL: "is not protected",
    GATE_UNKNOWN: "was not checked",
    GATE_EXPIRED: "has evidence that has expired",
    GATE_PARTIAL: "needs attention",
    GATE_STALE: "has evidence that is out of date",
}


@dataclass(frozen=True)
class Waiting:
    """One kind of evidence and the controls that could not be checked and read it."""

    source: str
    control_ids: tuple[str, ...]


@dataclass(frozen=True)
class RoadmapItem:
    priority: str
    row: ControlRow
    finding: Finding


@dataclass(frozen=True)
class OtherNote:
    """The notes of a control outside the top findings, numbered for the page."""

    number: int
    row: ControlRow
    finding: Finding


def _day(value: datetime | date | None) -> str:
    if value is None:
        return "No date"
    if isinstance(value, datetime):
        return iso_date(value)
    return value.isoformat()


ISO_DAY = re.compile(r"\d{4}-\d{2}-\d{2}")


def _is_iso_day(value: object) -> bool:
    """A free-text answer that is one date, so its cell keeps it on one line."""
    return isinstance(value, str) and ISO_DAY.fullmatch(value) is not None


@functools.cache
def _environment() -> Environment:
    environment = Environment(
        loader=FileSystemLoader(HERE / "templates"),
        autoescape=True,
        undefined=StrictUndefined,
        keep_trailing_newline=True,
    )
    environment.filters["day"] = _day
    environment.tests["iso_day"] = _is_iso_day
    return environment


# The Latin file of Inter. A letter it does not hold is drawn in the system font.
FONT_FILE = HERE.parent / "static/vendor/inter/inter-latin-opsz-normal.woff2"


@functools.cache
def font_base64() -> str:
    """The font file as it stands in a report, between `base64,` and `)`."""
    return base64.b64encode(FONT_FILE.read_bytes()).decode("ascii")


@functools.cache
def _font_face() -> Markup:
    return Markup(
        '@font-face { font-family: "Inter Variable"; font-style: normal; '
        "font-weight: 100 900; "
        f'src: url(data:font/woff2;base64,{font_base64()}) format("woff2"); }}\n'
    )


@functools.cache
def _stylesheet(name: str) -> Markup:
    text = (HERE / name).read_text(encoding="utf-8")
    # The comments explain the file to a developer; a report does not carry them.
    return Markup(re.sub(r"/\*.*?\*/\s*", "", text, flags=re.DOTALL).strip() + "\n")


def _numbers(view: ReportView) -> dict[str, str]:
    result = view.result
    titles = {row.control_id: row.title for row in view.rows}
    best = result.best_case
    best_text = (
        "Not shown: the evidence is too thin for a best case"
        if best is None
        else f"{format_fixed(best)} if every control that is not checked passed"
    )
    cap_text = ""
    if result.capped and result.cap is not None:
        cap = result.cap
        title = titles[cap.control_id].rstrip(".")
        cap_text = (
            f"The score of {format_fixed(result.raw)} is held at {cap.limit} because "
            f"{cap.control_id} {CAP_REASONS.get(cap.reason, 'limits it')} ({title})."
        )
    return {
        "score": format_fixed(result.score),
        "best_case": best_text,
        "coverage": percent(result.coverage),
        "band": result.band,
        "cap": cap_text,
    }


def running_footer() -> Markup:
    """The disclaimer and the product line as a CSS string, for the foot of every
    printed page (`@page` in base.html): a sheet in the middle of a long section
    carries the disclaimer too, and the page margin keeps it clear of the content."""
    text = f"{DISCLAIMER}\n{GENERATED_WITH}"
    escaped = text.replace("\\", "\\\\").replace('"', '\\"').replace("\n", "\\A ")
    return Markup(f'"{escaped}"')


def _render(name: str, view: ReportView, report_name: str, **more: object) -> bytes:
    template = _environment().get_template(name)
    html = template.render(
        view=view,
        ctx=view.context,
        report_name=report_name,
        disclaimer=DISCLAIMER,
        generated_with=GENERATED_WITH,
        font_css=_font_face(),
        css=_stylesheet("report.css"),
        print_css=_stylesheet("print.css"),
        running_footer=running_footer(),
        not_entered=NOT_ENTERED,
        **more,
    )
    return html.encode("utf-8")


def _domain_chart(view: ReportView) -> Markup:
    bars = [Bar(item.name, item.score, item.score_text) for item in view.domains]
    summary = "; ".join(f"{item.name} {item.score_text}" for item in view.domains)
    return bar_chart(
        "domain-chart",
        "Score by domain",
        f"Bars from 0 to 100, one for each domain. {summary}.",
        bars,
    )


def dial_of(view: ReportView) -> Markup:
    """The score dial of a view, as the cover of the quarterly review draws it."""
    result = view.result
    return score_dial(
        "score-dial",
        "Score",
        headline(result) + ".",
        result.score,
        format_fixed(result.score),
        "lower bound" if result.insufficient else "out of 100",
    )


def status_chart_of(view: ReportView) -> Markup:
    """The controls of a view by status as one bar, as the summary draws it."""
    summary = ", ".join(f"{label.text} {count}" for label, count in view.counts)
    return status_bar(
        "status-chart",
        "Controls by status",
        f"One bar split by status. {summary}.",
        [(label.key, count) for label, count in view.counts],
    )


def _waiting(view: ReportView) -> list[Waiting]:
    """The kinds of evidence the controls that were not checked read, the one most
    controls wait for first. A control that reads two kinds is under both.
    """
    by_source: dict[str, list[str]] = {}
    for row in view.rows:
        if row.label != NOT_CHECKED or row.read_undecided:
            continue
        # A control that no export of this edition fills still waits, under its
        # own line rather than under no kind at all.
        for source in row.read_from:
            by_source.setdefault(source, []).append(row.control_id)
    ordered = sorted(by_source.items(), key=lambda item: (-len(item[1]), item[0]))
    return [Waiting(source, tuple(ids)) for source, ids in ordered]


# What a report says of a control read but not decided when the snapshot kept no
# sentence of the check engine (a snapshot made before it was kept).
UNDECIDED_TEXT = "The export was read, but it does not hold what decides this control."


@dataclass(frozen=True)
class Undecided:
    """A control whose export was read but does not decide it, and why."""

    row: ControlRow
    why: str


def _undecided(view: ReportView) -> list[Undecided]:
    """The controls not checked although their export was read, in library order."""
    return [
        Undecided(row, view.context.observed.get(row.control_id) or UNDECIDED_TEXT)
        for row in view.rows
        if row.label == NOT_CHECKED and row.read_undecided
    ]


def _next_steps(view: ReportView) -> dict[str, str]:
    """The usual next step of each top finding the technician wrote no
    recommendation for. A control that passes on evidence grown old needs fresh
    evidence, not the fix of the control.
    """
    steps: dict[str, str] = {}
    for item in view.top_findings:
        if item.finding.recommend.strip():
            continue
        if item.row.status == "pass":
            steps[item.row.control_id] = REFRESH_EVIDENCE
        elif item.row.control_id in NEXT_STEPS:
            steps[item.row.control_id] = NEXT_STEPS[item.row.control_id]
    return steps


def _roadmap(view: ReportView) -> list[RoadmapItem]:
    items: list[RoadmapItem] = []
    for item in view.ranked:
        if not item.finding.recommend.strip():
            continue
        urgent = item.row.gate or item.row.label == NOT_PROTECTED
        items.append(RoadmapItem("Now" if urgent else "Next", item.row, item.finding))
    return items


def _other_notes(view: ReportView) -> list[OtherNote]:
    """The notes written for controls outside the top findings, in library order.

    A top finding prints all four lines and the roadmap prints what is recommended
    and by when, so a control is listed here when it has "What we did" or "What we
    need from you", or a recommendation or date that the roadmap does not carry.
    Every line the control page offers then reaches the report.
    """
    top = {item.row.control_id for item in view.top_findings}
    planned = {item.row.control_id for item in _roadmap(view)}
    notes: list[OtherNote] = []
    for row in view.rows:
        finding = view.context.findings.get(row.control_id)
        if finding is None or row.control_id in top:
            continue
        told = bool(finding.did.strip() or finding.need.strip())
        later = bool(finding.recommend.strip() or finding.by_when.strip())
        if told or (later and row.control_id not in planned):
            notes.append(OtherNote(len(notes) + 1, row, finding))
    return notes


def render_qbr(view: ReportView) -> bytes:
    """The quarterly review as HTML (UTF-8)."""
    states = (EVIDENCE_CURRENT, EVIDENCE_EXPIRING, EVIDENCE_EXPIRED, EVIDENCE_NONE)
    counted = [row for row in view.rows if row.label != NOT_APPLICABLE]
    evidence_counts = [
        (state, sum(1 for row in counted if row.evidence_state == state))
        for state in states
    ]
    due = view.expiring
    appendix = [
        (domain, [row for row in view.rows if row.domain_code == domain.code])
        for domain in view.domains
    ]
    return _render(
        "qbr.html",
        view,
        REPORT_NAMES[QBR],
        n=_numbers(view),
        score_dial=dial_of(view),
        status_chart=status_chart_of(view),
        waiting=_waiting(view),
        undecided=_undecided(view),
        undecided_text=UNDECIDED_TEXT,
        next_steps=_next_steps(view),
        not_checked=sum(1 for row in view.rows if row.label == NOT_CHECKED),
        domain_chart=_domain_chart(view),
        roadmap=_roadmap(view),
        other_notes=_other_notes(view),
        evidence_counts=evidence_counts,
        expiring=due[:EXPIRING_SHOWN],
        expiring_more=max(0, len(due) - EXPIRING_SHOWN),
        appendix=appendix,
    )


def render_insurance_pack(view: ReportView) -> bytes:
    """The insurance evidence pack as HTML (UTF-8)."""
    by_topic = {
        topic.key: [
            entry for entry in view.register if entry.control_id in topic.control_ids
        ]
        for topic in TOPICS
    }
    return _render(
        "insurance.html",
        view,
        REPORT_NAMES[INSURANCE],
        score_dial=None,  # the pack answers a form; its cover carries no score
        topics=view.topics,
        register_by_topic=by_topic,
        undecided_text=UNDECIDED_TEXT,
    )


def render_report(kind: str, view: ReportView) -> bytes:
    """The HTML of a report of the given kind (`qbr` or `insurance`)."""
    if kind == QBR:
        return render_qbr(view)
    if kind == INSURANCE:
        return render_insurance_pack(view)
    raise ValueError(f"{kind!r} is not a kind of report; use one of {KINDS}")
