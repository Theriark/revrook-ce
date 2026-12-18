# Reports

Two reports are built from a stored snapshot (`app/scoring/snapshot.py`): the quarterly
security review (QBR) and the cyber insurance evidence pack. The shipping format is HTML
with a print stylesheet. A PDF is that same file, printed on request by the browser of the
image (`app/reports/pdf.py`, see [The PDF of a report](#the-pdf-of-a-report)).

## From snapshot to file

| Step | Module | What it does |
| --- | --- | --- |
| View | `app/reports/view.py` | Reads the bytes of a snapshot (its digest is checked, so an edited pack is refused), scores its stored inputs, and joins the wording of the control library of the same ruleset version. A snapshot made by another ruleset version is refused. No clock, no database. |
| Labels | `app/reports/status.py` | Protected, Needs attention, Not protected, Not checked (and Not applicable), always an icon and words. |
| Topics | `app/reports/topics.py` | The insurance topics and their status (Met, Partly, Not met, Not checked). |
| Charts | `app/reports/charts.py` | Inline SVG, written here: the bar chart of the domains, the status bar of the summary and the score dial of the cover, each with a title and a description, its numbers printed beside it as text or as a table. |
| Check | `app/reports/completeness.py` | Blocks an export that claims more than its evidence shows. |
| Render | `app/reports/render.py` | Jinja2 with autoescape to one HTML file with its stylesheets inlined. |
| History | `app/reports/export.py` | Keeps an immutable copy and the SHA-256 of every exported file (a PDF is not kept). |

The same snapshot and the same context give the same bytes: the renderer reads no
clock, no random value and no unordered dictionary. The context is put together when a
file is previewed or exported (`app/ui/reports.py`): the details of the report builder,
the open exceptions of the client as they are at that moment (`open_exceptions` of
`app/posture.py`, not a copy kept in the snapshot) and the date of generation from the
clock of the application. A later preview of an older report therefore prints an
exception recorded after its snapshot; the export history keeps each exported file as
it was sent for `PACK_RETENTION_MONTHS` after the export (25 by default), then deletes
it. `tests/golden/reports` holds the six
reports of the worked clients A, B and C (written by `tools/make_report_golden.py`, read
by `tests/test_reports.py`).

## A claim needs dated evidence

Every counted control gets one of four labels (`label_for` of `app/reports/status.py`):

- **Not checked** when its result is unknown, when its evidence has no date or a date
  after the pack date, or when its evidence is older than its maximum age (expired),
  whatever its result;
- otherwise, with current dated evidence: **Protected** for a pass, **Needs
  attention** for a partial result and **Not protected** for a fail.

A control marked not applicable (27.0.0 has no way to mark one yet) is listed as Not
applicable and left out of every count. So a Protected label without dated, current evidence cannot be produced (a
property test draws 500 random states of all 51 controls and checks it). The
completeness check goes further and stops the export when the snapshot holds a pass,
partial or fail with no date or with evidence dated after the pack date (an unknown
result with no date does not stop it), a control marked not applicable with no reason
(and no second reviewer for a gate control), a finding or exception that names no
control, or details that are empty or too long.

## Escaping

Every text a person enters (MSP and client name, preparer, data sources, findings, plan
lines, exception owner, reason and compensating control, the reason and the reviewers of
a not-applicable decision, topic owners) goes through Jinja2 autoescape. A hostile name or
exception text is printed as text. This closes the limit recorded in `docs/controls.md`
and `docs/scoring-engine.md`: the reason of a not-applicable decision is copied into the
check result unescaped and is escaped here, where it is printed.

## The look of the document

A report is read as a document, not as a page of the application. On a screen each
section is a white sheet as wide as A4 and as tall as what it holds, on a stone desk.
The cover opens with a charcoal head (the one dark surface of a report): the name of
the MSP, the report, the client and the period. Under it the quarterly review draws
its score as a dial with the band, beside who prepared it, the dates, the data sources
and the snapshot; the insurance pack has no dial, because it answers a form. The
summary prints its three figures (score, evidence coverage, band) as one row and the
controls by status as one bar above the table of the same numbers. A finding is a line
of a list and says which evidence it is read from and how that evidence is dated.
When the snapshot keeps it, a finding also says **what was checked**: the sentence of
the check engine at the moment the snapshot was made (`control_result`, one row for
each control, written by `store_results` of `app/snapshots.py`); a snapshot made before
that prints none. Where the technician wrote no recommendation, a finding prints the
**usual next step** of its control (`app/reports/advice.py`: one general sentence for
each of the 51 controls, outside the ruleset; a control that passes on evidence grown
old asks for a fresh export instead); what the technician recommends takes its place.
The evidence
a control is read from is named as the evidence page names it (`read_from` of
`app/sources.py`): the exports that carry a field the control reads, for example
"Microsoft Entra registration export" or "Backup jobs export", never the shorthand of
the library. A control with no such export reads "No export of this edition". PC-ACC-07
and PC-BCK-02 are the exception: no export of this edition fills them, yet each maps
one field to an export, so they name the Microsoft Entra registration export and the
Backup jobs export and stay Not checked whatever is imported. Manual
evidence is recorded but does not count in 27.0.0, so a report never names it as read.
**What could not be checked** lists the kinds of evidence the controls that were not
checked read, the kind most of them wait for first; it is left out when every control
was checked. The roadmap and the plan are printed only when something was written, so
a client never reads an empty heading. **Notes on other controls** follows the top
findings when notes were written for a control outside them: what was done or what is
needed from the client, or a recommendation the roadmap does not carry
(`_other_notes` of `app/reports/render.py`); it too is left out when there is none. Each of the eight domains has a mark beside its
name (the coverage table, the appendix).

Printed (`print.css`), the cover is a sheet of its own, the appendix and the last page
start on a new sheet, and the sections between them follow one another, so a short
section leaves no sheet empty; a heading is never left alone at the foot of a sheet,
and every sheet carries its number. The surfaces that carry meaning by their colour
(the head of the cover, a table heading, a bar) ask the printer to keep them, so a
PDF saved from the browser looks like the screen without the background option.

The page **Preview and export** of the application draws its paper sheet the same way
(`app/ui/templates/report.html`): the dark head of the cover, the dial (`dial_of`) and
the status bar (`status_chart_of`) are the ones the file prints, so what a technician
sees before exporting is the cover and the summary of the file.

A report carries its typeface inside itself: the Latin file of Inter
(`app/static/vendor/inter`, the font file under the SIL Open Font License 1.1) as a `data:` font in front of
the stylesheet (`app/reports/render.py`), so it looks the same on the client's machine
as in revrook, on screen and in a PDF. It adds about 97 KB to every report (a report of
a worked client is about 170 KB). A letter the Latin file does not hold is drawn in the
system font. An export keeps the bytes it was made with.

## The PDF of a report

The card of the reports on **Preview and export** offers **Download PDF** for each
report (`GET /clients/<id>/reports/<id>/pdf/<kind>`). No PDF library is used, and
`scripts/e2e/reports.sh` checks that the image holds none.

- **How it is made.** `app/reports/pdf.py` hands the HTML file of the report (the bytes
  the preview shows) to `chromium-headless-shell`, the Debian package the image
  installs (`Dockerfile`), and returns what it prints. The report is designed for print
  (`app/reports/print.css`), so the PDF is what "Save as PDF" of a browser gives: A4,
  the cover on its own sheet, every sheet numbered, colours kept, and tagged for screen
  readers (a structure tree and `MarkInfo`, checked by `tests/test_report_pdf.py`).
  Nothing is drawn a second time, so the PDF cannot drift from the report.
- **What the browser may do.** It gets one file. A policy written into that file
  forbids scripts and every address except the `data:` font and logo the report
  carries; no host name is resolved; its profile and its home are a temporary folder
  that is removed with the file. It runs without its own sandbox, because a container
  gives it no user namespace: what it reads is the report revrook wrote, and the logo
  an administrator uploaded is the only part of it that came from outside.
- **One at a time.** A second request waits for the first, so the memory a browser
  takes is taken once. After 60 seconds the browser is stopped and the page says to
  print the preview instead.
- **Without a browser.** An installation run from source on a machine without a
  Chromium has no button; the card says how to print the preview.
- **Not kept.** A PDF has no row in the export history: the export stays the HTML file
  and its hash.
- **What it costs.** The browser and its libraries make the image about 785 MB larger
  on disk (335 MB to 1.12 GB) and 223 MB larger to download (78.6 MB to 301.7 MB), in
  one layer that later versions share, so a host pulls it once. The browser is 230 MB
  and its shared files 67 MB; LLVM, Mesa and Z3, which `libgbm1` pulls in and a browser
  with its GPU off never uses, are 196 MB. The peak memory of a print is not measured.

The licences of the browser and its libraries are in
[licences.md](licences.md#system-packages-of-the-image).

## The disclaimer and the brand

The report notice is a neutral baseline. Your own agreement with your client sets the
terms between you; Revrook-CE does not supply one. You can change the text in
`app/reports/disclaimer.py`. The text is built into the image: after an edit, rebuild
the image, and carry the edit over at each upgrade, which replaces the file.

The disclaimer (`app/reports/disclaimer.py`, its final wording for 27.0.0) is in the footer
of every section of the report on screen (each is one `.page` of the HTML) and in full on
the last page, with the line "Generated with revrook". In print, every printed page carries the disclaimer and the line at its foot, in the bottom page
margin beside the page number, so no content runs under it and a sheet in the middle
of a long section carries it too; the PDF of the report and a print from Chrome or
Edge draw it (a browser without page-margin boxes prints the full text on the last
page only); every
section starts with the report heading, and the last page has the full text. The business name is on the cover, under the logo of the business when one is set in
Settings (a PNG, JPEG or WebP file of at most 200 KB, known by its first bytes, never
SVG; it travels inside the report as a `data:` picture, on a white plate so that a
dark mark is seen on the dark head, and the preview policy allows `img-src data:` and
nothing else). **Prepared by** is the name the person chose on the Account page, or
the sign-in name when none is set, unless the report builder says otherwise. No
revrook logo is on a client page. The status colours and
the secondary text are the approved brand tokens and appear on white only;
`tests/test_report_contrast.py` reads every foreground and background pair of the report
stylesheets, as `tests/test_brand_contrast.py` does for the application.

## Export history

`export_report` runs the completeness check, renders the HTML, stores the bytes in the
evidence store under their SHA-256 and writes one `report_export` row (hash, size,
file name, key, user). The database refuses to change the file columns of that row
afterwards (migration 0004); it only lets the links to the snapshot and to the user be
cleared when that snapshot or user is deleted.
`read_export` checks the stored copy against the hash every time, so a copy altered on disk
is reported and never sent. Deleting a client deletes its exports and their files, and
the retention purge deletes an export and its kept copy (unless another row still uses
it) `PACK_RETENTION_MONTHS` after it was made, 25 by default.
