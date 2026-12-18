"""View models of the client pages: pure functions, no database and no request.

The checklist shows every control of the library as the report would show it today,
beside what changed since the last stored snapshot and why a row needs a look. The
evidence pages turn the stored items into one line per source, with the exports that
are out of date first, so the MSP knows which file to fetch next.
"""

from collections.abc import Collection, Mapping, Sequence
from dataclasses import asdict, dataclass
from datetime import UTC, datetime, timedelta
from urllib.parse import urlencode

from app.checks.identity import SELF_EXPLAINED
from app.checks.library import Library
from app.checks.model import ControlResult
from app.evidence.assurance import Assurance
from app.evidence.expiry import Freshness, state_of_item
from app.evidence.service import EvidenceView
from app.evidence.tools import TOOL_SOURCES, per_tool
from app.reports.status import (
    NEEDS_ATTENTION,
    NOT_APPLICABLE,
    NOT_CHECKED,
    NOT_PROTECTED,
    PROTECTED,
    StatusLabel,
    label_for,
)
from app.reports.topics import TOPICS
from app.reports.view import (
    EVIDENCE_EXPIRED,
    EVIDENCE_EXPIRING,
    ControlRow,
    ReportView,
)
from app.scoring.snapshot import (
    SnapshotError,
    SnapshotInput,
    parse_snapshot,
    score_snapshot,
)
from app.sources import control_sources as control_sources
from app.sources import (
    first_import_instruction,
    is_listed,
    is_shown,
    refresh_instruction,
    source_name,
)
from app.sources import source_max_ages as source_max_ages

NOT_ASSIGNED = "Not assigned"
# A file of a source of several tools that names no tool, in the source name.
ANOTHER_TOOL = "another tool"
NOT_MEASURED = "Not measured"
FLAGGED_LABELS = (NOT_PROTECTED, NEEDS_ATTENTION, NOT_CHECKED)
EXPIRED_FLAG = "Evidence expired"
EXPIRING_FLAG = "Evidence expires within 30 days"
EXCEPTION_FLAG = "Open exception"
LATEST = datetime.max.replace(tzinfo=UTC)
# The orders of the checklist: the key of `?sort=` and its words in the
# menu. The library order is the default and the order of the report.
CHECKLIST_SORTS = (
    ("library", "Library order"),
    ("status", "Status, worst first"),
    ("evidence", "Evidence, oldest first"),
    ("title", "Name, A to Z"),
)
CHECKLIST_SORT_KEYS = tuple(key for key, _ in CHECKLIST_SORTS)
MAX_CHECKLIST_SEARCH = 200
# Worst first: what is not protected, then what needs attention, then what nobody
# could check, then what is protected; a control marked not applicable goes last.
WORST_FIRST = (NOT_PROTECTED, NEEDS_ATTENTION, NOT_CHECKED, PROTECTED, NOT_APPLICABLE)
STATUS_RANK = {label.key: rank for rank, label in enumerate(WORST_FIRST)}
# Why a control is Not checked, in words for the person who reads the page.
REASON_TEXT = {
    "licence_or_scope": "The export has no such field, or the tool is not licensed.",
    "empty_population": "There was nothing of this kind to check.",
    "unresolved_values": "Some values in the export could not be read.",
    "no_artefact": "No artefact has been recorded for this control.",
    "lookup_failed": "A lookup failed, so nothing is claimed.",
    "no_permanent_assignment": "No permanent assignment was found to check.",
}

TOPIC_OF_CONTROL: dict[str, str] = {}
for _topic in TOPICS:
    for _control_id in _topic.control_ids:
        TOPIC_OF_CONTROL[_control_id] = _topic.key

# How an evidence source stands, shown like a status: an icon and the words.
CURRENT = StatusLabel("protected", "Current", "check")
STALE = StatusLabel("needs-attention", "Stale", "alert")
EXPIRED = StatusLabel("not-protected", "Expired", "cross")
MISSING = StatusLabel("not-checked", "Not imported", "question")
STATE_OF_FRESHNESS = {
    Freshness.CURRENT: CURRENT,
    Freshness.STALE: STALE,
    Freshness.EXPIRED: EXPIRED,
}


@dataclass(frozen=True)
class ChecklistRow:
    """One control on the checklist."""

    row: ControlRow
    coverage: str
    owner: str
    changed_from: StatusLabel | None
    reasons: tuple[str, ...]

    @property
    def changed(self) -> bool:
        """Whether the status differs from the last stored snapshot."""
        return self.changed_from is not None

    @property
    def flagged(self) -> bool:
        """Whether something about the row needs a look."""
        return bool(self.reasons)


def read_earlier(data: bytes | None) -> SnapshotInput | None:
    """The inputs of an earlier snapshot, or None when there is none or it is bad."""
    if data is None:
        return None
    try:
        return parse_snapshot(data)
    except SnapshotError:
        return None


def previous_labels(earlier: SnapshotInput | None) -> dict[str, StatusLabel]:
    """The status label every control had in an earlier snapshot."""
    if earlier is None:
        return {}
    scored = {item.control_id: item for item in score_snapshot(earlier).controls}
    labels: dict[str, StatusLabel] = {}
    for item in earlier.controls:
        labels[item.control_id] = label_for(
            item, scored[item.control_id], earlier.as_of
        )
    return labels


def reason_text(reason: str | None, detail: str = "") -> str:
    """The words for the reason a control is unknown; empty when there is none, or
    when the detail of the result already says the cause (its own words win)."""
    if reason is None or detail in SELF_EXPLAINED:
        return ""
    return REASON_TEXT.get(reason, reason)


def coverage_text(result: ControlResult | None, counts_problems: bool = False) -> str:
    """How much of the population passes, one form for every rule: "9 of 10 pass".

    A count rule ("few is good", such as administrators without MFA) stores the
    number of problems, not the number that pass, so what passes is the rest; a
    Protected count control reads "1 of 1 pass", never a coverage of 0.
    """
    if result is None or result.numerator is None or not result.denominator:
        return NOT_MEASURED
    passing = result.numerator
    if counts_problems:
        passing = result.denominator - result.numerator
    return f"{passing} of {result.denominator} pass"


# State rules whose outcome counts problems too ("pass count 0" in their vectors):
# PC-DEV-03 stores the devices past vendor support, PC-EML-05 the mailboxes that
# forward outside.
PROBLEM_COUNTS = frozenset({"PC-DEV-03", "PC-EML-05"})


def count_rules(library: Library) -> frozenset[str]:
    """The controls whose outcome counts problems (rule kind count, PROBLEM_COUNTS)."""
    counting = {c.id for c in library.controls if c.rule.kind == "count"}
    return frozenset(counting | (PROBLEM_COUNTS & {c.id for c in library.controls}))


def flags_of(row: ControlRow, excepted: bool) -> tuple[str, ...]:
    """Why a row needs a look: its status, old evidence or an open exception."""
    found: list[str] = []
    if row.label in FLAGGED_LABELS:
        found.append(row.label.text)
    if row.evidence_state == EVIDENCE_EXPIRED:
        found.append(EXPIRED_FLAG)
    elif row.evidence_state == EVIDENCE_EXPIRING:
        found.append(EXPIRING_FLAG)
    if excepted:
        found.append(EXCEPTION_FLAG)
    return tuple(found)


def checklist_rows(
    view: ReportView,
    results: Mapping[str, ControlResult],
    earlier: SnapshotInput | None,
    owners: Mapping[str, str],
    excepted: Collection[str],
    counted_problems: Collection[str] = (),
) -> list[ChecklistRow]:
    """Every control of the view as a checklist row, in the order of the library.

    `counted_problems` are the controls whose rule counts problems (count_rules).
    """
    before = previous_labels(earlier)
    rows: list[ChecklistRow] = []
    for row in view.rows:
        old = before.get(row.control_id)
        topic = TOPIC_OF_CONTROL.get(row.control_id, "")
        rows.append(
            ChecklistRow(
                row=row,
                coverage=coverage_text(
                    results.get(row.control_id), row.control_id in counted_problems
                ),
                owner=owners.get(topic, NOT_ASSIGNED),
                changed_from=old if old is not None and old != row.label else None,
                reasons=flags_of(row, row.control_id in excepted),
            )
        )
    return rows


def only_flagged(rows: Sequence[ChecklistRow]) -> list[ChecklistRow]:
    """The rows whose status changed or that need a look; nothing else."""
    return [item for item in rows if item.changed or item.flagged]


@dataclass(frozen=True)
class ChecklistQuery:
    """What the person asked the checklist for; every value is known.

    `show`, `domain` and `status` narrow the rows, `q` searches them and `sort`
    orders them. `params` is the query part of the checklist's address with some
    values changed, starting with a question mark; a default value is left out
    and the template writes the path itself.
    """

    show: str = "all"
    domain: str = ""
    status: str = ""
    q: str = ""
    sort: str = "library"

    def params(self, **changes: str) -> str:
        values = {**asdict(self), **changes}
        default = asdict(ChecklistQuery())
        kept = {key: value for key, value in values.items() if value != default[key]}
        return f"?{urlencode(kept)}" if kept else ""

    @property
    def sort_words(self) -> str:
        return dict(CHECKLIST_SORTS)[self.sort]

    @property
    def refined(self) -> bool:
        """Whether a search, a status or an order other than the library's is in
        use: the toolbar then offers to reset them."""
        return bool(self.q or self.status or self.sort != "library")


def read_search(text: str) -> str:
    """The words of a search: spaces folded, at most MAX_CHECKLIST_SEARCH long."""
    return " ".join(text.split())[:MAX_CHECKLIST_SEARCH]


def search_rows(rows: Sequence[ChecklistRow], words: str) -> list[ChecklistRow]:
    """The rows whose name, id, domain or owner holds the words, in any case."""
    if not words:
        return list(rows)
    wanted = words.casefold()
    return [
        item
        for item in rows
        if wanted in item.row.title.casefold()
        or wanted in item.row.control_id.casefold()
        or wanted in item.row.domain_name.casefold()
        or wanted in item.owner.casefold()
    ]


def sort_rows(rows: Sequence[ChecklistRow], sort: str) -> list[ChecklistRow]:
    """The rows in the chosen order; rows that tie keep the library order.

    status: worst first, then the gate controls, then the heaviest; evidence: the
    controls with no dated evidence first, then the oldest; title: by name.
    """
    if sort == "status":
        return sorted(
            rows,
            key=lambda item: (
                STATUS_RANK.get(item.row.label.key, len(STATUS_RANK)),
                not item.row.gate,
                -item.row.weight,
            ),
        )
    if sort == "evidence":
        return sorted(
            rows,
            key=lambda item: (
                item.row.evidence_at is not None,
                item.row.evidence_at or LATEST,
            ),
        )
    if sort == "title":
        return sorted(rows, key=lambda item: item.row.title.casefold())
    return list(rows)


@dataclass(frozen=True)
class SourceRow:
    """One evidence source of a client: its newest export and how old it is (for a
    source of several tools, the oldest file that counts: app/evidence/tools.py)."""

    code: str
    name: str
    state: StatusLabel
    captured_at: datetime | None
    expires_at: datetime | None
    exports: int
    refresh: str | None


def _measured(
    view: EvidenceView, max_days: int | None, as_of: datetime | None
) -> tuple[Freshness, datetime | None]:
    """The state and the stale-after moment of an export under the controls' age."""
    if max_days is None or as_of is None or view.expires_at is None:
        return view.freshness, view.expires_at
    stale_at = min(view.expires_at, view.captured_at + timedelta(days=max_days))
    return state_of_item(view.captured_at, stale_at, as_of), stale_at


def item_state(
    view: EvidenceView, max_ages: Mapping[str, int], as_of: datetime
) -> StatusLabel:
    """The state of one stored export, measured as its source row measures it, so
    the item list and the sources table of the evidence page agree."""
    if view.assurance is not Assurance.AUTOMATIC_EXPORT:
        return STATE_OF_FRESHNESS[view.freshness]
    freshness, _ = _measured(view, max_ages.get(view.source_code), as_of)
    return STATE_OF_FRESHNESS[freshness]


def source_rows(
    views: Sequence[EvidenceView],
    wanted: Collection[str],
    max_ages: Mapping[str, int] | None = None,
    as_of: datetime | None = None,
) -> list[SourceRow]:
    """One row per source, by name: every source with an export, and every source
    that a control reads (`wanted`) even when nothing was imported yet.

    `views` come newest first (as `list_evidence` gives them), so the first export of
    a source is its newest. With `max_ages` (source_max_ages) and `as_of`, a source is
    measured by the strictest control that reads it, as the checklist measures it;
    without them, by the age the store gave the export. Internal test sources and
    sources no control reads (app/sources.py, is_listed) are left out.
    """
    newest: dict[str, EvidenceView] = {}
    counts: dict[str, int] = {}
    by_tool: dict[str, list[tuple[EvidenceView, str | None]]] = {}
    for view in views:
        if view.assurance is not Assurance.AUTOMATIC_EXPORT:
            continue
        if not is_listed(view.source_code):
            continue
        counts[view.source_code] = counts.get(view.source_code, 0) + 1
        newest.setdefault(view.source_code, view)
        if view.source_code in TOOL_SOURCES:
            by_tool.setdefault(view.source_code, []).append((view, view.tool))
    names: dict[str, str] = {}
    for code, candidates in by_tool.items():
        # Several tools: the files that count are the newest of each tool, and the
        # source is as fresh as the oldest of them (the first to go stale).
        counted = per_tool(candidates)
        newest[code] = min(counted, key=lambda view: view.captured_at)
        # The named tools by name, then a file that names no tool, in words.
        tools = sorted({view.tool for view in counted if view.tool})
        if any(not view.tool for view in counted):
            tools.append(ANOTHER_TOOL)
        if len(counted) > 1 or counted[0].tool:
            names[code] = f"{source_name(code)} ({', '.join(tools)})"
    rows: list[SourceRow] = []
    for code, view in newest.items():
        freshness, stale_at = _measured(view, (max_ages or {}).get(code), as_of)
        state = STATE_OF_FRESHNESS[freshness]
        rows.append(
            SourceRow(
                code=code,
                name=names.get(code, source_name(code)),
                state=state,
                captured_at=view.captured_at,
                expires_at=stale_at,
                exports=counts[code],
                refresh=None if state == CURRENT else refresh_instruction(code),
            )
        )
    for code in wanted:
        if code not in newest and is_listed(code):
            rows.append(
                SourceRow(
                    code=code,
                    name=source_name(code),
                    state=MISSING,
                    captured_at=None,
                    expires_at=None,
                    exports=0,
                    refresh=first_import_instruction(code),
                )
            )
    return sorted(rows, key=lambda item: (item.name, item.code))


def refresh_list(rows: Sequence[SourceRow]) -> list[SourceRow]:
    """The sources to refresh: the oldest export first, then sources never imported."""

    def order(item: SourceRow) -> tuple[int, datetime, str]:
        if item.captured_at is None:
            return (1, LATEST, item.name)
        return (0, item.captured_at, item.name)

    return sorted((item for item in rows if item.refresh is not None), key=order)


@dataclass(frozen=True)
class EvidenceFacts:
    """The verdict band of the evidence page: one status and five counts.

    The status is read from the source rows the page already shows; nothing is
    scored here.
    """

    label: StatusLabel
    sources: int
    current: int
    to_refresh: int
    # Sources never imported need a first export, not a fresh one: counted apart.
    not_imported: int
    items: int


NO_EVIDENCE = StatusLabel("not-checked", "No evidence yet", "question")
ALL_CURRENT = StatusLabel("protected", "Every export is current", "check")


def _count_words(count: int, word: str) -> str:
    return f"{count} {word}"


def evidence_facts(
    rows: Sequence[SourceRow], views: Sequence[EvidenceView]
) -> EvidenceFacts:
    """The status pill and the counts of the evidence page.

    The pill names the worst state among the sources: stale exports alone need
    attention; an expired export or a source never imported counts for nothing, so
    the pill is not protected and says how many of each. A client without any item
    has no evidence yet. Nothing is scored here: the states come from the rows.
    """
    # The items a person sees, the same set as "Everything imported" lists (an
    # internal test source is neither listed nor counted), so the two numbers agree.
    shown = [view for view in views if is_shown(view.source_code)]
    to_refresh = [row for row in rows if row.refresh is not None]
    stale = sum(1 for row in to_refresh if row.state == STALE)
    expired = sum(1 for row in to_refresh if row.state == EXPIRED)
    missing = sum(1 for row in to_refresh if row.state == MISSING)
    if not shown:
        label = NO_EVIDENCE
    elif not to_refresh:
        label = ALL_CURRENT
    else:
        parts: list[str] = []
        if stale:
            parts.append(_count_words(stale, "stale"))
        if expired:
            parts.append(_count_words(expired, "expired"))
        if missing:
            parts.append(_count_words(missing, "not imported"))
        text = ", ".join(parts)
        if expired or missing:
            label = StatusLabel("not-protected", text, "cross")
        else:
            label = StatusLabel("needs-attention", text, "alert")
    return EvidenceFacts(
        label=label,
        sources=len(rows),
        current=len(rows) - len(to_refresh),
        to_refresh=stale + expired,
        not_imported=missing,
        items=len(shown),
    )
