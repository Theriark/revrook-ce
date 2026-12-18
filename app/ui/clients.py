"""The client pages: list, overview, checklist, control, exceptions, evidence.

The overview, the checklist and the control page show the client as it is today: the
newest export of every source, run through the check engine, with the report's own
wording and status labels. Nothing on them is stored. A snapshot is stored only when a
report is made (app/ui/reports.py). The list reads the newest stored snapshot of each
client for its posture (app/ui/clientlist.py) and runs no check.
"""

from collections.abc import Sequence
from dataclasses import dataclass, replace
from datetime import UTC, date, datetime, timedelta
from typing import Annotated, Any

from fastapi import APIRouter, Form, Request, Response
from fastapi.responses import HTMLResponse
from sqlalchemy import and_, func, or_, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.audit import add_audit_event
from app.checks.dnscheck import DEFAULT_SELECTORS
from app.checks.library import Control
from app.checks.model import ControlResult
from app.clients import create_client
from app.drafts import load_draft, save_finding
from app.evidence.errors import ClientNotFoundError, ItemNotFoundError
from app.evidence.locking import lock_client
from app.evidence.service import EvidenceView, list_evidence
from app.exceptions import ExceptionEntry, exception_problems, is_overdue
from app.models import (
    AppUser,
    AuditEvent,
    Client,
    EvidenceItem,
    ExceptionRecord,
    Snapshot,
)
from app.posture import LiveClient, load_live, view_of
from app.reports.completeness import MAX_SHORT, MAX_TEXT
from app.reports.status import LABELS, StatusLabel
from app.reports.view import ControlRow, Finding, ReportContext, ReportView, iso_date
from app.snapshots import earlier_bytes
from app.sources import DNS_SOURCE, INTERNAL_SOURCES, is_shown, source_name
from app.textcheck import control_character, normalise_breaks
from app.ui.auth import redirect
from app.ui.charts import age_bars, band_counts
from app.ui.clientlist import (
    FILTERS,
    NO_EVIDENCE,
    ClientCard,
    ListQuery,
    days_between,
    filter_counts,
    last_reports,
    matches,
    paginate,
    read_query,
    select_rows,
)
from app.ui.common import (
    ControlIdPath,
    FormError,
    RowId,
    guarded,
    is_htmx,
    library_of,
    page,
    parse_day,
    read_period,
    sentence,
)
from app.ui.dashboard import (
    EVENT_WORDS,
    MAX_ATTENTION,
    MAX_EVENTS,
    attention_items,
    change_lines,
    posture_of,
    segments_of,
)
from app.ui.horizon import review_horizon
from app.ui.imports import dns_schedule
from app.ui.overview import domain_lines
from app.ui.viewmodels import (
    CHECKLIST_SORT_KEYS,
    CHECKLIST_SORTS,
    NOT_ASSIGNED,
    ChecklistQuery,
    SourceRow,
    checklist_rows,
    control_sources,
    count_rules,
    coverage_text,
    evidence_facts,
    item_state,
    only_flagged,
    read_earlier,
    read_search,
    reason_text,
    refresh_list,
    search_rows,
    sort_rows,
    source_max_ages,
    source_rows,
)
from app.web import cipher_of, clock_of, session_factory

router = APIRouter()
SHOW_CHOICES = ("all", "flagged")
# A status of the checklist: one of the four counted labels (a segment of a chart)
# or Not applicable (the status menu of the checklist).
STATUS_CHOICES = tuple(label.key for label in LABELS)
# The control drawer (templates/_drawer.html): a control asked for by htmx with this
# target is answered as the fragment the drawer holds, not as the whole page.
DRAWER_TARGET = "control-drawer-body"
DRAWER_TEMPLATE = "_control_drawer.html"
MAX_REVIEW_YEARS = 5
# A review that is already due when the exception is added would be overdue from
# the first day, and the register would say "Next review" with a day gone by.
PAST_REVIEW = "The review date is in the past. Choose today or a later day."
NO_SUCH_CONTROL = "There is no such control."
# The message of the exceptions register after a redirect, chosen by its `done` query
# (a message in the page itself would not survive the redirect of the form).
EXCEPTION_DONE = {
    "added": "The exception was added to the register.",
    "closed": "The exception was closed. It stays in the register as closed.",
}
# The message of the evidence page after the DNS check ran (`?done=`).
DNS_DONE = {
    "dns": "The DNS check ran and its result is stored as evidence.",
    "dns-weekly": "The DNS check ran, its result is stored, and it runs again "
    "every Monday.",
}


@dataclass(frozen=True)
class Loaded:
    """A client as it is today, ready for a page."""

    live: LiveClient
    view: ReportView
    earlier: bytes | None
    evidence: list[EvidenceView]


async def newest_snapshots(session: AsyncSession) -> list[tuple[int, dict[str, Any]]]:
    """The newest stored snapshot document of every active client."""
    found = await session.execute(
        select(Snapshot.client_id, Snapshot.inputs)
        .join(Client, Client.id == Snapshot.client_id)
        .where(Client.archived_at.is_(None))
        .distinct(Snapshot.client_id)
        .order_by(Snapshot.client_id, Snapshot.as_of.desc(), Snapshot.id.desc())
    )
    return [(client_id, document) for client_id, document in found.all()]


async def client_cards(request: Request, now: datetime) -> list[ClientCard]:
    """Every client with its exports, the date of the newest and its last report."""
    async with session_factory(request)() as session:
        rows = await session.execute(
            select(
                Client.id,
                Client.name,
                func.count(EvidenceItem.id),
                func.max(EvidenceItem.captured_at),
            )
            .select_from(Client)
            # The items a person sees, as the evidence page counts them: an
            # internal test source is neither listed there nor counted here.
            .outerjoin(
                EvidenceItem,
                and_(
                    EvidenceItem.client_id == Client.id,
                    EvidenceItem.source_code.not_in(INTERNAL_SOURCES),
                ),
            )
            .where(Client.archived_at.is_(None))
            .group_by(Client.id, Client.name)
            .order_by(Client.name, Client.id)
        )
        lines = rows.all()
        reports = last_reports(await newest_snapshots(session))
    cards: list[ClientCard] = []
    for client_id, name, count, newest in lines:
        days = None if newest is None else days_between(newest, now)
        cards.append(
            ClientCard(client_id, name, count, newest, days, reports.get(client_id))
        )
    return cards


async def clients_response(
    request: Request,
    user: AppUser,
    errors: list[str],
    name: str,
    status_code: int = 200,
    query: ListQuery | None = None,
) -> Response:
    query = query or ListQuery()
    cards = await client_cards(request, clock_of(request)())
    shown = paginate(select_rows(cards, query), query.page)
    counts = filter_counts(cards, query)
    # The bands follow the search and the filter, not the band chosen, so the
    # chart still shows the other bands to move to.
    unbanded = replace(query, band="")
    context: dict[str, Any] = {
        "title": "Clients",
        "nav": "clients",
        "rows": shown.items,
        "page": shown,
        "query": query,
        "filters": [(key, label, counts[key]) for key, label in FILTERS],
        "bands": band_counts([card for card in cards if matches(card, unbanded)]),
        "total": len(cards),
        "no_evidence": NO_EVIDENCE,
        "errors": errors,
        "name": name,
    }
    return page(request, "clients.html", user, context, status_code)


@router.get("/clients")
async def clients_page(
    request: Request,
    q: str = "",
    show: str = "all",
    sort: str = "name",
    order: str = "asc",
    density: str = "comfortable",
    page: str = "1",
    band: str = "",
) -> Response:
    async def handle(user: AppUser) -> Response:
        query = read_query(q, show, sort, order, density, page, band)
        return await clients_response(request, user, [], "", query=query)

    return await guarded(request, handle)


@router.post("/clients")
async def clients_create(
    request: Request, name: Annotated[str, Form()] = ""
) -> Response:
    async def handle(user: AppUser) -> Response:
        try:
            async with session_factory(request)() as session, session.begin():
                client = await create_client(
                    session, cipher_of(request), name, actor_user_id=user.id
                )
        except ValueError as error:
            errors = [sentence(str(error))]
            return await clients_response(request, user, errors, name, 422)
        return redirect(f"/clients/{client.id}")

    return await guarded(request, handle)


def needed_sources(request: Request) -> list[str]:
    """The sources that a control reads and that revrook can fill: a file with an
    importer, or the public DNS check, which revrook runs itself."""
    importers = set(request.app.state.importers.source_codes()) | {DNS_SOURCE}
    reads = control_sources(library_of(request)).values()
    wanted = {code for codes in reads for code in codes}
    return sorted(wanted & importers)


def client_sources(
    request: Request, views: list[EvidenceView], now: datetime
) -> list[SourceRow]:
    """The source rows of one client, each measured by the strictest control that
    reads it, so the evidence pages and the checklist say the same thing."""
    ages = source_max_ages(library_of(request))
    return source_rows(views, needed_sources(request), ages, now)


async def load_client(
    request: Request, user: AppUser, client_id: int, start: date, end: date
) -> Loaded:
    """The client today: check results, the report view and the stored evidence."""
    library = library_of(request)
    now = clock_of(request)()
    async with session_factory(request)() as session:
        live = await load_live(session, library, client_id, now)
        earlier = await earlier_bytes(session, client_id)
        evidence = await list_evidence(session, client_id, now)
    context = ReportContext(
        msp_name="",
        client_name=live.name,
        period_start=start,
        period_end=end,
        prepared_by=user.username,
        generated_on=now.date(),
    )
    return Loaded(live, view_of(live, library, context, earlier), earlier, evidence)


def client_context(loaded: Loaded, section: str, title: str) -> dict[str, Any]:
    """What every page of one client has in common."""
    return {
        "title": f"{title} - {loaded.live.name}",
        "nav": "clients",
        "client_id": loaded.live.client_id,
        "client_name": loaded.live.name,
        "section": section,
    }


async def client_events(session: AsyncSession, client_id: int) -> list[AuditEvent]:
    """The newest audit events that changed this client, its evidence or reports."""
    named = func.jsonb_extract_path_text(AuditEvent.detail, "client_id") == str(
        client_id
    )
    targeted = and_(
        AuditEvent.target_type == "client", AuditEvent.target_id == str(client_id)
    )
    found = await session.execute(
        select(AuditEvent)
        .where(AuditEvent.action.in_(list(EVENT_WORDS)), or_(named, targeted))
        .order_by(AuditEvent.occurred_at.desc(), AuditEvent.id.desc())
        .limit(MAX_EVENTS)
    )
    return list(found.scalars())


async def actor_names(session: AsyncSession) -> dict[int, str]:
    found = await session.execute(select(AppUser.id, AppUser.username))
    return {user_id: username for user_id, username in found.all()}


@router.get("/clients/{client_id}")
async def overview(
    request: Request,
    client_id: RowId,
    period_start: str = "",
    period_end: str = "",
) -> Response:
    async def handle(user: AppUser) -> Response:
        now = clock_of(request)()
        errors: list[str] = []
        try:
            start, end = read_period(
                period_start.strip(), period_end.strip(), now.date()
            )
        except FormError as error:
            # The reason is shown on the overview, above the picker, with what was
            # typed kept; the page shows the default period meanwhile.
            errors.append(str(error))
            start, end = read_period("", "", now.date())
        loaded = await load_client(request, user, client_id, start, end)
        rows = client_sources(request, loaded.evidence, now)
        name = loaded.live.name
        excepted = {entry.control_id for entry in loaded.live.exceptions}
        attention = attention_items(client_id, name, loaded.view, excepted)
        async with session_factory(request)() as session:
            events = await client_events(session, client_id)
            users = await actor_names(session)
        context = client_context(loaded, "overview", "Overview")
        context.update(
            view=loaded.view,
            period_start=period_start.strip() if errors else start.isoformat(),
            period_end=period_end.strip() if errors else end.isoformat(),
            period_shown_start=start.isoformat(),
            period_shown_end=end.isoformat(),
            period_end_max=now.date().isoformat(),
            errors=errors,
            refresh=refresh_list(rows),
            posture=posture_of(
                client_id,
                name,
                loaded.view,
                read_earlier(loaded.earlier),
                len(loaded.evidence),
            ),
            status_segments=segments_of(loaded.view.counts),
            domains=domain_lines(loaded.view.domains),
            attention=attention[:MAX_ATTENTION],
            attention_total=len(attention),
            changes=change_lines(events, {client_id: name}, users, now),
            # Paths without their leading slash: the template writes the slash, so
            # every link in a template is visibly same-origin.
            client_actions=[
                {
                    "path": f"clients/{client_id}/checklist?show=flagged",
                    "text": "Review what changed or needs a look",
                    "primary": False,
                },
                {
                    "path": (
                        f"clients/{client_id}/reports"
                        f"?period_start={start.isoformat()}"
                        f"&period_end={end.isoformat()}"
                    ),
                    "text": "Prepare a report",
                    "primary": True,
                },
            ],
        )
        return page(
            request,
            "client_overview.html",
            user,
            context,
            422 if errors else 200,
        )

    return await guarded(request, handle)


def domain_name_of(request: Request, code: str) -> str:
    """The name of a domain of the library; FormError (422) for a code it has not."""
    for domain in library_of(request).domains:
        if domain.code == code:
            return domain.name
    codes = ", ".join(domain.code for domain in library_of(request).domains)
    raise FormError(f"Domain must be one of {codes}.")


def status_of_key(key: str) -> StatusLabel:
    """The status with this key; FormError (422) when there is none."""
    for label in LABELS:
        if label.key == key:
            return label
    raise FormError(f"Status must be one of {', '.join(STATUS_CHOICES)}.")


@router.get("/clients/{client_id}/checklist")
async def checklist(
    request: Request,
    client_id: RowId,
    show: str = "all",
    domain: str = "",
    status: str = "",
    q: str = "",
    sort: str = "library",
) -> Response:
    """The checklist, narrowed by `show` (all or flagged), by `domain` (a code of
    the library, from a segment of a chart) and `status` (a label, from a segment
    or the status menu), searched by `q` and ordered by `sort`."""

    async def handle(user: AppUser) -> Response:
        if show not in SHOW_CHOICES:
            raise FormError("Show must be all or flagged.")
        if sort not in CHECKLIST_SORT_KEYS:
            raise FormError(f"Sort must be one of {', '.join(CHECKLIST_SORT_KEYS)}.")
        domain_name = domain_name_of(request, domain) if domain else ""
        status_label = status_of_key(status) if status else None
        query = ChecklistQuery(show, domain, status, read_search(q), sort)
        start, end = read_period("", "", clock_of(request)().date())
        loaded = await load_client(request, user, client_id, start, end)
        async with session_factory(request)() as session:
            draft = await load_draft(session, client_id)
        excepted = {entry.control_id for entry in loaded.live.exceptions}
        rows = checklist_rows(
            loaded.view,
            loaded.live.results,
            read_earlier(loaded.earlier),
            draft.owners,
            excepted,
            count_rules(library_of(request)),
        )
        flagged = only_flagged(rows)
        shown = flagged if show == "flagged" else rows
        if domain:
            shown = [item for item in shown if item.row.domain_code == domain]
        if status_label is not None:
            shown = [item for item in shown if item.row.label == status_label]
        shown = sort_rows(search_rows(shown, query.q), query.sort)
        narrowed = ""
        if domain_name and status_label is not None:
            narrowed = f"{domain_name}, {status_label.text.lower()}"
        elif domain_name:
            narrowed = domain_name
        elif status_label is not None:
            narrowed = status_label.text
        context = client_context(loaded, "checklist", "Checklist")
        context.update(
            rows=shown,
            total=len(rows),
            flagged_total=len(flagged),
            show=show,
            domain=domain,
            status=status,
            query=query,
            statuses=LABELS,
            sorts=CHECKLIST_SORTS,
            narrowed=narrowed,
            has_earlier=loaded.earlier is not None,
            # The Owner column shows only once a topic owner is set (report builder)
            has_owners=any(item.owner != NOT_ASSIGNED for item in rows),
            not_assigned=NOT_ASSIGNED,
        )
        return page(request, "checklist.html", user, context)

    return await guarded(request, handle)


def suggested_sentence(row: ControlRow) -> str:
    """A plain sentence to start from, made from the status and the evidence."""
    base = f"{row.title.rstrip('.')}: {row.label.text.lower()}."
    if row.evidence_at is None:
        return f"{base} No dated evidence was available at the pack date."
    kind = row.assurance.lower()
    return f"{base} The evidence is dated {iso_date(row.evidence_at)} ({kind})."


def wants_drawer(request: Request) -> bool:
    """Whether the control was asked for by the drawer (htmx names its target)."""
    return is_htmx(request) and request.headers.get("hx-target") == DRAWER_TARGET


def control_of(request: Request, control_id: str) -> Control:
    """The control of the library with this id; FormError (404) when there is none."""
    for control in library_of(request).controls:
        if control.id == control_id:
            return control
    raise FormError(NO_SUCH_CONTROL, 404)


@router.get("/clients/{client_id}/controls/{control_id}")
async def control_page(
    request: Request, client_id: RowId, control_id: ControlIdPath
) -> Response:
    async def handle(user: AppUser) -> Response:
        control = control_of(request, control_id)
        now = clock_of(request)()
        start, end = read_period("", "", now.date())
        loaded = await load_client(request, user, client_id, start, end)
        async with session_factory(request)() as session:
            draft = await load_draft(session, client_id)
        row = next(item for item in loaded.view.rows if item.control_id == control_id)
        result: ControlResult = loaded.live.results[control_id]
        notes = [
            (entry, is_overdue(entry, now))
            for entry in loaded.live.exceptions
            if entry.control_id == control_id
        ]
        context = client_context(loaded, "checklist", control.id)
        context.update(
            control=control,
            # The sources by the names of the evidence page, as the report
            # names them (the library's letters are its own shorthand).
            read_from=list(row.read_from),
            crumb_leaf=control.id,
            row=row,
            result=result,
            finding=draft.findings.get(control_id, Finding()),
            exceptions=notes,
            suggestion=suggested_sentence(row),
            reason=reason_text(result.reason, result.detail),
            coverage=coverage_text(
                result, control.id in count_rules(library_of(request))
            ),
        )
        name = DRAWER_TEMPLATE if wants_drawer(request) else "control.html"
        return page(request, name, user, context)

    return await guarded(request, handle)


@router.post("/clients/{client_id}/controls/{control_id}/note")
async def control_note(
    request: Request,
    client_id: RowId,
    control_id: ControlIdPath,
    did: Annotated[str, Form()] = "",
    recommend: Annotated[str, Form()] = "",
    need: Annotated[str, Form()] = "",
    by_when: Annotated[str, Form()] = "",
) -> Response:
    """Autosave of the notes of one control (htmx posts here as the person types)."""

    async def handle(user: AppUser) -> Response:
        control_of(request, control_id)
        note = Finding(did=did, recommend=recommend, need=need, by_when=by_when)
        async with session_factory(request)() as session, session.begin():
            saved = await save_finding(
                session,
                client_id,
                control_id,
                note,
                user_id=user.id,
                now=clock_of(request)(),
            )
        if not is_htmx(request):
            return redirect(f"/clients/{client_id}/controls/{control_id}")
        stamp = saved.astimezone(UTC).strftime("%H:%M:%S")
        return HTMLResponse(
            f'<span role="status">Saved at {stamp} UTC.</span>',
            headers={"Cache-Control": "no-store"},
        )

    return await guarded(request, handle)


@dataclass(frozen=True)
class ExceptionLine:
    """One row of the exceptions register."""

    id: int
    control_id: str
    title: str
    owner: str
    reason: str
    compensating_control: str | None
    review_date: date
    overdue: bool
    closed: bool


async def exception_lines(
    request: Request, session: AsyncSession, client_id: int, today: date
) -> list[ExceptionLine]:
    if await session.get(Client, client_id) is None:
        raise ClientNotFoundError("There is no client with this id.")
    titles = {control.id: control.title for control in library_of(request).controls}
    rows = await session.execute(
        select(ExceptionRecord)
        .where(ExceptionRecord.client_id == client_id)
        .order_by(
            ExceptionRecord.closed_at.is_not(None),
            ExceptionRecord.review_date,
            ExceptionRecord.id,
        )
    )
    lines: list[ExceptionLine] = []
    for row in rows.scalars():
        closed = row.closed_at is not None
        lines.append(
            ExceptionLine(
                id=row.id,
                control_id=row.control_id,
                title=titles.get(row.control_id, row.control_id),
                owner=row.owner,
                reason=row.reason,
                compensating_control=row.compensating_control,
                review_date=row.review_date,
                overdue=not closed and row.review_date < today,
                closed=closed,
            )
        )
    return lines


async def exceptions_response(
    request: Request,
    user: AppUser,
    client_id: int,
    errors: list[str],
    form: dict[str, str],
    status_code: int = 200,
    message: str | None = None,
) -> Response:
    now = clock_of(request)()
    async with session_factory(request)() as session:
        lines = await exception_lines(request, session, client_id, now.date())
        client = await session.get(Client, client_id)
    assert client is not None
    controls = [(item.id, item.title) for item in library_of(request).controls]
    context: dict[str, Any] = {
        "title": f"Exceptions - {client.name}",
        "nav": "clients",
        "client_id": client_id,
        "client_name": client.name,
        "section": "exceptions",
        "rows": lines,
        # The review horizon over the register and the days left on each row:
        # both count from the same today as the overdue flag.
        "today": now.date(),
        "horizon": review_horizon(lines, now.date()),
        "controls": controls,
        "errors": errors,
        "form": form,
        "message": message,
    }
    return page(request, "exceptions.html", user, context, status_code)


@router.get("/clients/{client_id}/exceptions")
async def exceptions_page(
    request: Request, client_id: RowId, done: str = ""
) -> Response:
    async def handle(user: AppUser) -> Response:
        message = EXCEPTION_DONE.get(done)
        return await exceptions_response(
            request, user, client_id, [], {}, message=message
        )

    return await guarded(request, handle)


def text_problems(label: str, value: str, limit: int) -> list[str]:
    if len(value) > limit:
        return [f"{label} is longer than {limit} characters."]
    if control_character(value, allow_breaks=True) is not None:
        return [f"{label} contains a control character."]
    return []


@router.post("/clients/{client_id}/exceptions")
async def exceptions_add(
    request: Request,
    client_id: RowId,
    control_id: Annotated[str, Form()] = "",
    owner: Annotated[str, Form()] = "",
    reason: Annotated[str, Form()] = "",
    compensating_control: Annotated[str, Form()] = "",
    review_date: Annotated[str, Form()] = "",
) -> Response:
    async def handle(user: AppUser) -> Response:
        now = clock_of(request)()
        form = {
            "control_id": control_id.strip(),
            "owner": owner.strip(),
            "reason": normalise_breaks(reason).strip(),
            "compensating_control": normalise_breaks(compensating_control).strip(),
            "review_date": review_date.strip(),
        }
        problems: list[str] = []
        if form["control_id"] not in {c.id for c in library_of(request).controls}:
            problems.append("Choose one of the controls.")
        problems += text_problems("The owner", form["owner"], MAX_SHORT)
        problems += text_problems("The reason", form["reason"], MAX_TEXT)
        compensating = form["compensating_control"]
        problems += text_problems("The compensating control", compensating, MAX_TEXT)
        review: date | None = None
        try:
            review = parse_day(form["review_date"], "The review date")
        except FormError as error:
            problems.append(str(error))
        if review is not None:
            limit = now.date() + timedelta(days=366 * MAX_REVIEW_YEARS)
            if review > limit:
                problems.append("The review date is more than five years away.")
            elif review < now.date():
                problems.append(PAST_REVIEW)
        # The owner and the reason are flagged together with the review date, so a
        # form sent empty names every required field at once. The checks do not
        # read the date, so today stands in for one that is missing or refused.
        entry = ExceptionEntry(
            form["control_id"],
            form["owner"],
            form["reason"],
            compensating or None,
            review or now.date(),
        )
        problems += [sentence(item) for item in exception_problems(entry)]
        if problems:
            return await exceptions_response(
                request, user, client_id, problems, form, 422
            )
        async with session_factory(request)() as session, session.begin():
            await lock_client(session, client_id)
            record = ExceptionRecord(
                client_id=client_id,
                control_id=form["control_id"],
                owner=form["owner"],
                reason=form["reason"],
                compensating_control=compensating or None,
                review_date=parse_day(form["review_date"], "The review date"),
            )
            session.add(record)
            await session.flush()
            add_audit_event(
                session,
                "exception.added",
                actor_user_id=user.id,
                target_type="exception_record",
                target_id=record.id,
                detail={"client_id": client_id, "control_id": record.control_id},
            )
        return redirect(f"/clients/{client_id}/exceptions?done=added")

    return await guarded(request, handle)


@router.post("/clients/{client_id}/exceptions/{exception_id}/close")
async def exceptions_close(
    request: Request, client_id: RowId, exception_id: RowId
) -> Response:
    async def handle(user: AppUser) -> Response:
        async with session_factory(request)() as session, session.begin():
            await lock_client(session, client_id)
            record = await session.get(ExceptionRecord, exception_id)
            if record is None or record.client_id != client_id:
                raise ItemNotFoundError("There is no such exception for this client.")
            if record.closed_at is None:
                record.closed_at = clock_of(request)()
                add_audit_event(
                    session,
                    "exception.closed",
                    actor_user_id=user.id,
                    target_type="exception_record",
                    target_id=record.id,
                    detail={"client_id": client_id},
                )
        return redirect(f"/clients/{client_id}/exceptions?done=closed")

    return await guarded(request, handle)


async def evidence_response(
    request: Request,
    user: AppUser,
    client_id: int,
    *,
    done: str = "",
    dns_form: dict[str, Any] | None = None,
    errors: Sequence[str] = (),
    status_code: int = 200,
) -> Response:
    """The evidence page of a client.

    A DNS check that was refused comes back here: `errors` say why, shown on the
    card of the check, and `dns_form` keeps what was typed in place of the
    domains of the weekly check.
    """
    now = clock_of(request)()
    async with session_factory(request)() as session:
        client = await session.get(Client, client_id)
        if client is None:
            raise ClientNotFoundError("There is no client with this id.")
        views = await list_evidence(session, client_id, now)
    schedule = await dns_schedule(request, client_id)
    config = schedule.config if schedule is not None else {}
    rows = client_sources(request, views, now)
    ages = source_max_ages(library_of(request))
    items = [
        (view, item_state(view, ages, now), source_name(view.source_code))
        for view in views
        if is_shown(view.source_code)
    ]
    context: dict[str, Any] = {
        "title": f"Evidence and imports - {client.name}",
        "nav": "clients",
        "client_id": client_id,
        "client_name": client.name,
        "section": "evidence",
        "sources": rows,
        "refresh": refresh_list(rows),
        # The age bar of each source row, matched by its code in the table.
        "ages": {bar.code: bar for bar in age_bars(rows, now)},
        "items": items,
        "facts": evidence_facts(rows, views),
        # The import page opens on this client.
        "client_actions": [
            {
                "path": f"imports?client_id={client_id}",
                "text": "Import evidence",
                "primary": True,
            },
        ],
        "done_message": DNS_DONE.get(done, ""),
        # The domains of the weekly check, so the next run starts from them.
        "dns": {
            "domains": ", ".join(config.get("domains", [])),
            # Only what was added: the two defaults are checked on every run, and
            # a schedule saved before they were left out still holds them.
            "selectors": ", ".join(
                name
                for name in config.get("selectors", [])
                if name not in DEFAULT_SELECTORS
            ),
            "weekly": schedule is not None and schedule.enabled,
        },
        "errors": list(errors),
    }
    if dns_form is not None:
        context["dns"] = dns_form
    return page(request, "evidence_imports.html", user, context, status_code)


@router.get("/clients/{client_id}/evidence")
async def evidence_page(request: Request, client_id: RowId, done: str = "") -> Response:
    async def handle(user: AppUser) -> Response:
        return await evidence_response(request, user, client_id, done=done)

    return await guarded(request, handle)
