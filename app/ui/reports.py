"""Reports: the builder, the preview, the export and the export history.

A report is made from a stored snapshot (`app/snapshots.py`) and the notes of the
draft (`app/drafts.py`). The preview is the HTML of the report itself, served with a
policy of its own (inline styles, nothing else), because the report carries its
stylesheet inside the file. An export goes through `export_report`: the completeness
check, an immutable copy under its SHA-256 and one row of history. A download reads
that copy back and checks it against its hash, for the client named in the address.
"""

import asyncio
import base64
import logging
from datetime import UTC, datetime
from typing import Annotated, Any

from fastapi import APIRouter, Form, Request, Response
from fastapi.responses import HTMLResponse
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.audit import add_audit_event
from app.drafts import load_draft, save_details
from app.evidence.errors import ClientNotFoundError
from app.evidence.locking import lock_client
from app.models import AppUser, Client, EvidenceItem, Snapshot
from app.posture import load_live, open_exceptions, view_from
from app.preferences import get_logo, get_msp_name
from app.reports.completeness import completeness_problems
from app.reports.export import (
    ExportRecord,
    export_filename,
    export_report,
    list_exports,
    read_export,
)
from app.reports.pdf import PdfError, pdf_of
from app.reports.render import (
    INSURANCE,
    KINDS,
    QBR,
    REPORT_NAMES,
    dial_of,
    render_report,
    status_chart_of,
)
from app.reports.topics import TOPIC_KEYS, TOPICS, Topic
from app.reports.view import ReportContext, ReportError, ReportView, iso_date
from app.scoring.snapshot import SnapshotError, parse_snapshot
from app.security import with_no_transform
from app.snapshots import (
    earlier_bytes,
    list_snapshots,
    load_observed,
    load_snapshot,
    recent_twin,
    store_results,
    store_snapshot,
)
from app.sources import is_listed, source_name
from app.ui.account import display_name_of
from app.ui.auth import redirect
from app.ui.charts import HISTORY_RANGES, history_days, read_range
from app.ui.common import (
    FormError,
    RowId,
    guarded,
    is_htmx,
    library_of,
    page,
    read_period,
)
from app.ui.dashboard import (
    MAX_SNAPSHOTS,
    NARROW_CHART,
    ReportPoint,
    report_points,
    trend_chart,
)
from app.web import clock_of, files_of, session_factory

router = APIRouter()
# Routes that answer with a file, not a page (the page checks read `router`).
files_router = APIRouter()
logger = logging.getLogger("revrook.web")
# The preview is the report as it would be sent: its own inline style, and the
# typeface it carries inside itself as a data: font. Nothing else, and no script.
PREVIEW_POLICY = (
    "default-src 'none'; style-src 'unsafe-inline'; font-src data:; "
    "img-src data:; "
    "base-uri 'none'; form-action 'none'; frame-ancestors 'none'"
)
NO_SUCH_REPORT = "There is no such report."
# The message of the builder after the redirect of the details form (without
# script); with script the form shows "Saved at" in place.
DETAILS_SAVED = "The details were saved."
KIND_LIST = [(QBR, REPORT_NAMES[QBR]), (INSURANCE, REPORT_NAMES[INSURANCE])]


async def client_points(
    session: AsyncSession, client_id: int
) -> tuple[list[ReportPoint], bool]:
    """The stored reports of the client as points, oldest first (the newest
    MAX_SNAPSHOTS of them), each with the id of its row so a mark can open it, and
    whether older reports were left out."""
    found = await session.execute(
        select(Snapshot.client_id, Snapshot.inputs, Snapshot.id)
        .where(Snapshot.client_id == client_id)
        .order_by(Snapshot.as_of.desc(), Snapshot.id.desc())
        .limit(MAX_SNAPSHOTS + 1)
    )
    rows = found.all()
    points = report_points(
        [
            (owner, document, snapshot_id)
            for owner, document, snapshot_id in rows[:MAX_SNAPSHOTS]
        ]
    )
    return points, len(rows) > MAX_SNAPSHOTS


async def history_of(
    session: AsyncSession, client_id: int, name: str, now: datetime, span: str
) -> dict[str, Any]:
    """The score history chart of one client over `span` (a key of HISTORY_RANGES):
    one line through every stored report of the range, drawn wide and narrow like
    the Home trend, with a mark per report that opens it."""
    points, capped = await client_points(session, client_id)
    days = history_days(span, points, now)
    names = {client_id: name}
    return {
        "history": trend_chart(points, names, now, days=days, max_lines=1),
        "history_narrow": trend_chart(
            points, names, now, days=days, max_lines=1, size=NARROW_CHART
        ),
        "span": span,
        "spans": HISTORY_RANGES,
        "reports_total": len(points),
        "reports_capped": capped,
        "reports_cap": MAX_SNAPSHOTS,
    }


PRINT_INSTEAD = "Open the preview and print it from your browser (Save as PDF)."
NO_PDF = f"This installation has no browser to make a PDF with. {PRINT_INSTEAD}"
PDF_FAILED = f"The PDF could not be made this time. {PRINT_INSTEAD}"


def check_kind(kind: str) -> str:
    """The kind of report, or FormError (404) when there is no such report."""
    if kind not in KINDS:
        raise FormError(NO_SUCH_REPORT, 404)
    return kind


async def used_sources(
    session: AsyncSession, client_id: int, evidence_ids: list[int]
) -> tuple[str, ...]:
    """The names of the sources whose evidence a snapshot rests on, sorted (an
    internal test source and a source no control reads are left out)."""
    if not evidence_ids:
        return ()
    found = await session.execute(
        select(EvidenceItem.source_code)
        .where(
            EvidenceItem.client_id == client_id,
            EvidenceItem.id.in_(evidence_ids),
        )
        .distinct()
    )
    return tuple(
        sorted(source_name(code) for code in found.scalars() if is_listed(code))
    )


async def build_report_view(
    request: Request,
    session: AsyncSession,
    user: AppUser,
    client_id: int,
    snapshot_id: int,
) -> ReportView:
    """The view of a stored snapshot with the details the technician has written."""
    client = await session.get(Client, client_id)
    if client is None:
        raise ClientNotFoundError("There is no client with this id.")
    row, data = await load_snapshot(session, client_id, snapshot_id)
    try:
        evidence = parse_snapshot(data).evidence
    except SnapshotError as error:
        raise ReportError(str(error)) from None
    ids = [int(ref.evidence_id) for ref in evidence if ref.evidence_id.isdecimal()]
    draft = await load_draft(session, client_id)
    logo = await get_logo(session)
    context = ReportContext(
        msp_name=await get_msp_name(session),
        client_name=client.name,
        period_start=row.period_start,
        period_end=row.period_end,
        prepared_by=draft.prepared_by or display_name_of(user),
        generated_on=clock_of(request)().date(),
        data_sources=await used_sources(session, client_id, ids),
        findings=draft.findings,
        next_quarter_plan=draft.plan,
        exceptions=await open_exceptions(session, client_id),
        topic_owners=draft.owners,
        asked_topics=draft.asked,
        observed=await load_observed(session, snapshot_id),
        logo=(
            None
            if logo is None
            else (logo.media_type, base64.b64encode(logo.data).decode("ascii"))
        ),
    )
    previous = await earlier_bytes(session, client_id, row.as_of, row.id)
    return view_from(data, library_of(request), context, previous)


@router.get("/clients/{client_id}/reports")
async def builder_page(
    request: Request,
    client_id: RowId,
    period_start: str = "",
    period_end: str = "",
    saved: str = "",
    span: str = "",
) -> Response:
    async def handle(user: AppUser) -> Response:
        return await builder_response(
            request, user, client_id, period_start, period_end, saved=saved, span=span
        )

    return await guarded(request, handle)


async def builder_response(
    request: Request,
    user: AppUser,
    client_id: int,
    period_start: str,
    period_end: str,
    *,
    saved: str = "",
    span: str = "",
) -> Response:
    """The report builder for a period.

    A period that cannot be used (a date that is not one, an end before the start
    or in the future, a period too long) is shown on the builder with what was
    typed and the status 422, never as a page of its own.
    """
    now = clock_of(request)()
    today = now.date()
    errors: list[str] = []
    try:
        start, end = read_period(period_start.strip(), period_end.strip(), today)
        shown_start, shown_end = start.isoformat(), end.isoformat()
    except FormError as error:
        errors.append(str(error))
        shown_start, shown_end = period_start.strip(), period_end.strip()
    chosen = read_range(span)
    async with session_factory(request)() as session:
        client = await session.get(Client, client_id)
        if client is None:
            raise ClientNotFoundError("There is no client with this id.")
        draft = await load_draft(session, client_id)
        listed = await list_snapshots(session, client_id)
        msp_name = await get_msp_name(session)
        history = await history_of(session, client_id, client.name, now, chosen)
    topics: list[tuple[Topic, str, bool]] = []
    for topic in TOPICS:
        asked = draft.asked is None or topic.key in draft.asked
        topics.append((topic, draft.owners.get(topic.key, ""), asked))
    context: dict[str, Any] = {
        "title": f"Report builder - {client.name}",
        "nav": "clients",
        "client_id": client_id,
        "client_name": client.name,
        "section": "reports",
        "period_start": shown_start,
        "period_end": shown_end,
        # The last day a period may end on (the max of its date field).
        "period_end_max": today.isoformat(),
        "errors": errors,
        "msp_name": msp_name,
        "prepared_by": draft.prepared_by or display_name_of(user),
        "plan_text": "\n".join(draft.plan),
        "topics": topics,
        "snapshots": listed.lines,
        # Whether older reports exist that the list leaves out: exactly
        # MAX_LISTED reports are all listed, and the note says "All".
        "snapshots_more": listed.more,
        "saved_at": draft.saved_at,
        "message": DETAILS_SAVED if saved == "1" else None,
        **history,
    }
    return page(request, "reports.html", user, context, 422 if errors else 200)


@router.post("/clients/{client_id}/reports/details")
async def save_report_details(request: Request, client_id: RowId) -> Response:
    """Autosave of the report details (htmx posts here as the person types)."""

    async def handle(user: AppUser) -> Response:
        form = await request.form(max_fields=100)
        owners: dict[str, str] = {}
        asked: list[str] = []
        for key in TOPIC_KEYS:
            owner = form.get(f"owner-{key}")
            if isinstance(owner, str):
                owners[key] = owner
            if form.get(f"ask-{key}") is not None:
                asked.append(key)
        plan = form.get("plan")
        preparer = form.get("prepared_by")
        async with session_factory(request)() as session, session.begin():
            saved = await save_details(
                session,
                client_id,
                plan_text=plan if isinstance(plan, str) else "",
                owners=owners,
                asked=asked,
                prepared_by=preparer if isinstance(preparer, str) else "",
                user_id=user.id,
                now=clock_of(request)(),
            )
        if not is_htmx(request):
            return redirect(f"/clients/{client_id}/reports?saved=1")
        stamp = saved.astimezone(UTC).strftime("%H:%M:%S")
        return HTMLResponse(
            f'<span role="status">Saved at {stamp} UTC.</span>',
            headers={"Cache-Control": "no-store"},
        )

    return await guarded(request, handle)


@router.post("/clients/{client_id}/reports/snapshot")
async def make_snapshot(
    request: Request,
    client_id: RowId,
    period_start: Annotated[str, Form()] = "",
    period_end: Annotated[str, Form()] = "",
) -> Response:
    """Store the state of the client today as the snapshot of a report."""

    async def handle(user: AppUser) -> Response:
        now = clock_of(request)()
        try:
            start, end = read_period(
                period_start.strip(), period_end.strip(), now.date()
            )
        except FormError:
            # The builder shows why, with the period as it was sent.
            return await builder_response(
                request, user, client_id, period_start, period_end
            )
        async with session_factory(request)() as session, session.begin():
            await lock_client(session, client_id)
            live = await load_live(session, library_of(request), client_id, now)
            # A second click of the same button opens the report the first made.
            twin = await recent_twin(session, client_id, live.snapshot, start, end)
            if twin is not None:
                return redirect(f"/clients/{client_id}/reports/{twin}")
            snapshot_id = await store_snapshot(
                session, client_id, live.snapshot, start, end
            )
            await store_results(session, snapshot_id, live.results.values())
            add_audit_event(
                session,
                "snapshot.created",
                actor_user_id=user.id,
                target_type="snapshot",
                target_id=snapshot_id,
                detail={"client_id": client_id},
            )
        return redirect(f"/clients/{client_id}/reports/{snapshot_id}")

    return await guarded(request, handle)


@router.get("/clients/{client_id}/reports/{snapshot_id}")
async def report_page(
    request: Request, client_id: RowId, snapshot_id: RowId
) -> Response:
    async def handle(user: AppUser) -> Response:
        async with session_factory(request)() as session:
            view = await build_report_view(
                request, session, user, client_id, snapshot_id
            )
        context: dict[str, Any] = {
            "title": f"Report - {view.context.client_name}",
            "nav": "clients",
            "client_id": client_id,
            "client_name": view.context.client_name,
            "section": "reports",
            "snapshot_id": snapshot_id,
            "crumb_leaf": f"Report of {iso_date(view.snapshot.as_of)}",
            "view": view,
            # The sheet of the page is drawn with the dial and the bar of the file.
            "score_dial": dial_of(view),
            "status_chart": status_chart_of(view),
            # The sheet is the cover and summary of the quarterly review, so it
            # carries that file's own name rather than a name of its own.
            "sheet_report_name": REPORT_NAMES[QBR],
            "problems": completeness_problems(view),
            "kinds": KIND_LIST,
            # Without a browser on the machine the page says how to print one.
            "pdf": request.app.state.pdf_browser is not None,
        }
        return page(request, "report.html", user, context)

    return await guarded(request, handle)


@router.get("/clients/{client_id}/reports/{snapshot_id}/preview/{kind}")
async def preview(
    request: Request, client_id: RowId, snapshot_id: RowId, kind: str
) -> Response:
    async def handle(user: AppUser) -> Response:
        check_kind(kind)
        async with session_factory(request)() as session:
            view = await build_report_view(
                request, session, user, client_id, snapshot_id
            )
        return Response(
            content=render_report(kind, view),
            media_type="text/html",
            headers={
                "Content-Security-Policy": PREVIEW_POLICY,
                "Cache-Control": "no-store",
            },
        )

    return await guarded(request, handle)


@files_router.get("/clients/{client_id}/reports/{snapshot_id}/pdf/{kind}")
async def pdf(
    request: Request, client_id: RowId, snapshot_id: RowId, kind: str
) -> Response:
    """The report as a PDF file: the file the preview shows, printed."""

    async def handle(user: AppUser) -> Response:
        check_kind(kind)
        browser = request.app.state.pdf_browser
        if browser is None:
            raise FormError(NO_PDF, 404)
        async with session_factory(request)() as session:
            view = await build_report_view(
                request, session, user, client_id, snapshot_id
            )
        html = render_report(kind, view)
        try:
            # One browser at a time: a second request waits for the first.
            async with request.app.state.pdf_turn:
                data = await asyncio.to_thread(pdf_of, html, browser)
        except PdfError as error:
            logger.warning("A report could not be printed to PDF: %s", error)
            raise FormError(PDF_FAILED, 503) from error
        name = export_filename(kind, view).removesuffix(".html") + ".pdf"
        return Response(
            content=data,
            media_type="application/pdf",
            headers={
                "Content-Disposition": f'attachment; filename="{name}"',
                "Cache-Control": with_no_transform("no-store"),
            },
        )

    return await guarded(request, handle)


@router.post("/clients/{client_id}/reports/{snapshot_id}/export")
async def export(
    request: Request,
    client_id: RowId,
    snapshot_id: RowId,
    kind: Annotated[str, Form()] = "",
) -> Response:
    async def handle(user: AppUser) -> Response:
        if kind not in KINDS:
            raise FormError("Choose the report to export: the review or the pack.")
        async with session_factory(request)() as session, session.begin():
            # The lock comes first: a client being deleted is waited for, and the
            # export then finds it gone (404) instead of leaving a file behind.
            await lock_client(session, client_id)
            view = await build_report_view(
                request, session, user, client_id, snapshot_id
            )
            record, _ = await export_report(
                session,
                files_of(request),
                view,
                kind,
                client_id=client_id,
                snapshot_id=snapshot_id,
                user_id=user.id,
            )
        return redirect(f"/clients/{client_id}/exports?exported={record.id}")

    return await guarded(request, handle)


@router.get("/clients/{client_id}/exports")
async def history_page(
    request: Request, client_id: RowId, exported: str = ""
) -> Response:
    async def handle(user: AppUser) -> Response:
        async with session_factory(request)() as session:
            client = await session.get(Client, client_id)
            if client is None:
                raise ClientNotFoundError("There is no client with this id.")
            records = await list_exports(session, client_id)
            wanted: set[int] = set()
            for item in records:
                if item.exported_by_id is not None:
                    wanted.add(item.exported_by_id)
            names: dict[int, str] = {}
            if wanted:
                found = await session.execute(
                    select(AppUser.id, AppUser.username).where(AppUser.id.in_(wanted))
                )
                for user_id, username in found.all():
                    names[user_id] = username
        rows: list[tuple[ExportRecord, str, str]] = []
        for item in records:
            who = names.get(item.exported_by_id or 0, "Unknown")
            rows.append((item, who, REPORT_NAMES[item.kind]))
        context: dict[str, Any] = {
            "title": f"Export history - {client.name}",
            "nav": "clients",
            "client_id": client_id,
            "client_name": client.name,
            "section": "exports",
            "rows": rows,
            "exported": exported if exported.isdecimal() else "",
        }
        return page(request, "exports.html", user, context)

    return await guarded(request, handle)


@router.get("/clients/{client_id}/exports/{export_id}/download")
async def download(request: Request, client_id: RowId, export_id: RowId) -> Response:
    async def handle(user: AppUser) -> Response:
        async with session_factory(request)() as session:
            record, data = await read_export(
                session, files_of(request), client_id, export_id
            )
        # The file is what was hashed, byte for byte. It goes out as an opaque
        # download (not text/html) and with no-transform, so an edge that rewrites
        # HTML (e-mail address obfuscation) leaves it alone.
        return Response(
            content=data,
            media_type="application/octet-stream",
            headers={
                "Content-Disposition": f'attachment; filename="{record.filename}"',
                "Cache-Control": with_no_transform("no-store"),
            },
        )

    return await guarded(request, handle)
