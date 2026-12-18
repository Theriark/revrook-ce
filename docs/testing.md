# Testing notes

How to run the tests is in `docs/development.md`. This page records what the page
tests measure and how.

## Page render time

The rule: a page renders in under 500 ms of server time with 100 clients.

What is measured. `tests/test_ui_routes.py::test_page_render_stays_under_half_a_second_with_100_clients`
seeds 100 clients: one with the six generic fixtures and a report, and 99
more with one evidence item each (the six generic sources taken in turn), so the
database holds 105 evidence items and every client in the list has evidence. It asks
for each page once so its template is built, then times the second request of each
page with `time.perf_counter()` around the request, through the application itself
(httpx `ASGITransport`, no network, no browser). The time is the time of the
application and its database queries; it does not include a browser, the network or
the first request of a page. The pages are the client list, the overview, the
checklist, the evidence page, the report builder and the report page. Every one must
stay under 0.5 seconds (`MAX_SECONDS` in the test).

Where it runs. The test runs in the job `3 - pytest with PostgreSQL 16 (shard N of 4)` of
`.github/workflows/ci.yml` and in the job `Test suite on the commit Development runs (shard N
of 4)` of `.github/workflows/promote-stage.yml`, each on a GitHub-hosted `ubuntu-latest` runner
with the PostgreSQL 16 service container of the workflow. The coverage jobs only combine the
data of the shards; they run no test.

Where the number is. The test prints, in the log of that job:

```text
page render, 100 clients, 105 evidence items: slowest page <path> <seconds> s on <runner name>
page render time <path> <seconds> s        (one line for each page)
```

and, on GitHub Actions, the same first line as a notice annotation titled
`Page render time` on the run. The measurement is only meaningful on the machine
that ran it, so no number is kept on this page: read it in the log of the run. A
slower machine needs a looser limit, not a change of the check.

## Structure of the pages and reports (no axe)

The pages and the reports are checked for colour contrast, and the pages and reports
listed under "Where it runs" for the structure of their HTML. axe-core needs a browser
and html5lib is not in the development lock, so neither is run, and no dependency is
added for it: `tests/html_structure.py` reads each page with `html.parser` of the
standard library and lists what is wrong.

What it checks, on each page it reads (the Account page and Import evidence are not
read):

- every element that is opened is closed in order, and nothing is closed that was
  not opened; no block element opens directly inside a paragraph (one inside an
  inline element of the paragraph, such as `<p><span><div>`, is not caught);
- the root element has a `lang` attribute; there is exactly one `h1` and one `main`;
- every `id` is used once, and every `label for`, `aria-labelledby`,
  `aria-describedby`, `aria-controls` and `hx-target` names an `id` that exists;
- every `img` has an `alt` attribute;
- every `input`, `select` and `textarea` a person fills in has a label (`label for`,
  a label around it, or `aria-label` / `aria-labelledby`).

Where it runs (`tests/test_web_pages_structure.py`):

- every page of the page modules (Home, the clients, the Explorer, the reports, the
  site pages and System), read from the routes of the application, plus the home page,
  the evidence integrity page, the profile editor and the 404 page, signed in, for a
  client with normal data and a client whose name, notes, plan, owners, exception
  and business name are HTML markup; the preview and the download of the review and the
  pack are checked the same way;
- the review and the pack of the worked clients A, B and C, and of client B with
  hostile text in every field a person writes;
- the sign-in and first-run pages, rendered from their templates.

What it does not check: colour contrast (`tests/test_brand_contrast.py` and
`tests/test_report_contrast.py` do), the order of the headings, focus order, how a
screen reader announces a page, and anything a browser decides when it lays out the
page. Those need a browser and are checked by hand before a release.

## What the page tests cover

- every page and every state-changing route of those page modules, read from the routes of the
  application, answers someone who is not signed in with a redirect to the sign-in
  page, and a post without the CSRF token, or with an out-of-date one, with 403 (a
  page form gets the problem page with a plain sentence; the API keeps its JSON);
- a client goes from the period picker to an exported review through the pages
  (`scripts/e2e/web_interface.sh` does the same against the compose stack in check 9);
- every status on a page is an icon and its words;
- the checklist filter keeps exactly the rows that changed or need a look;
- the evidence page names the export to refresh, the oldest first;
- an address that cannot be used is a 4xx, never a 500; an export of another client
  is a 404, and a report of one client opened, previewed or exported under another
  client is a 404 (`tests/test_web_pages_structure.py`);
- an autosave that is refused (the client was deleted, the session ended, the text
  is too long) shows its reason in the status line of the form instead of the last
  "saved" message;
- a note is counted with LF line breaks, as the browser counts it for `maxlength`,
  although the form sends CRLF;
- a second click of **Make the report for this period** within 30 seconds opens the
  report the first click made instead of storing a second snapshot.
