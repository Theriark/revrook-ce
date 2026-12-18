# 2. Home and clients

## Home: where every client stands

Signed in, you land on **Home**. Every time it loads, it works out each client from
that client's newest evidence as it stands today, so an import changes it at once. Only
the score chart, the sparklines, the change the stat cards show since the last reports
(today's counts against the last stored report of each client) and the last line of
each client card under **What moves the score** (today's score against the client's
last stored report, for example "Down 0.2 since 2026-11-27") read the stored reports.

![Home at 1440 px, light theme](../images/home-1440.png)

Every signed-in page opens with the top bar, except the report file that **Preview**
opens: the breadcrumb of the page on the left; **Search clients** (the **/** key
reaches it from anywhere outside a field; the clients list has its own search
instead), the theme switch and the account menu on the right
([9. The top bar, the filters in use and bulk actions](09-top-bar-filters-and-bulk-actions.md#the-top-bar)).
Under it the title of the page, one line on what it is for and its one primary action
(on Home, **Add a client**); on a client page the tabs of the client follow.

From top to bottom:

1. Four stat cards in one strip under the page title: clients, controls protected,
   controls that need work and exports to refresh (an expired or stale export; a
   source that has never been imported is not counted there, and the note of the card
   names it apart as not imported yet). Controls protected and controls that need work
   show the change since the last reports, and the first three a sparkline of their
   weeks.
2. **Needs work**: the controls that are Not protected and those that need attention,
   across all clients, the most urgent first (gate controls first, then Not protected
   before Needs attention, then by weight). **Open** shows the control in a drawer over the page
   ([4. The checklist](04-checklist-and-control-notes.md#the-drawer-and-the-page-of-a-control)).
   A client with an open exception for that control says so on the row. The five most
   urgent are listed; the line under them names the clients of the remaining controls
   with their counts, and each name opens that client's checklist.
3. **Score over time** from the stored reports of the last 7, 30 or 90 days, beside
   Needs work from 1280 px. Up to six clients are drawn, the ones with the newest
   reports, as the card says. **Show the numbers** opens the table behind the chart.
   Point at a mark, or reach it with Tab and the arrow keys, for its exact values; a
   mark opens that report. The name of each client stands at the end of its line, tied
   to it by a short leader when names are moved apart so they do not overlap.
4. **What moves the score**: a dark panel with the gauge of the mean score of every
   client with evidence (in the quiet colour, and called a lower bound, when it counts
   a client whose evidence is too thin) beside the stage of the client street, one
   office per client, its building picked by its score in five steps (below 25, 25 to
   50, 50 to 75, 75 to 90, 90 and over), which opens with **Show the 3D view** and is
   drawn only once you press it in this browser ([8. Scenes, the folded rail and the
   Evidence Explorer](08-scenes-rail-and-explorer.md));
   then the score drivers described below. **How the score works** opens the mean of
   the clients with evidence and the colour key.
   The pictures of this guide show the 3D view switched on.
5. **Controls by domain** as one bar per domain, beside **Recent changes** from 1280 px:
   the newest entries of the audit trail that changed a client, its evidence, its
   exceptions or its reports, or the settings of the business, with who made each
   change; the entries of the nightly retention purge are not listed. A deleted client is named by its number. This
   row is not pictured: on the installation pictured, its entries can name a
   sign-in account the development seed made before it stopped making accounts (see
   the [capture manifest](../images/README.md)).

The picture above is the page at 1440 px wide down to the score drivers, ending above
Controls by domain and Recent changes. On a tablet the navigation wraps on two rows at
the top and the cards stand two to a row; on a phone they stand one to a row and the navigation wraps too, its links
without their icons, in two or three rows.

![Home at 768 px (tablet view), light theme](../images/home-768.png)

![Home on a phone at 390 px, light theme](../images/home-390.png)

![The gauge and the client street on a phone at 390 px, light theme](../images/home-390-rookery.png)

## What moves the score

Every score is out of a hundred. The score drivers split those hundred points of each
client into what it earns and what costs it the rest, with the arithmetic of the
scoring engine, so the parts add up to a hundred exactly and nothing is estimated.

![How the score works opened, over the score drivers, at 1440 px, light theme](../images/home-1440-drivers.png)

1. **The summary** gives the mean score over the clients with evidence and names the
   driver that costs the most points on average. When it counts a client whose evidence
   is too thin for a score, it says that the mean is a lower bound.
2. **The bar and its legend**: **Earned** (the points the evidence shows), **Not
   protected**, **Partly met** and **Not checked** (a status), **Evidence type**
   (manual artefacts and attestations are recorded but not scored in this version, so
   this part stays empty),
   **Evidence age** (evidence past its maximum age counts for less) and **Gate cap** (a
   gate control that is not met holds the score down). Solid fills are a status,
   lighter fills the evidence and a dashed box the gate cap, so no driver is told by
   its colour alone.
3. **One card per client**: the name, the score and the band, its bar, the driver that
   costs it the most in words, the gate control that holds the score, and the three
   controls that cost the most points, each opening the control drawer. A client whose
   evidence is too thin has a dashed outline round its bar and **at least** before its
   score; a client without evidence has no bar and a link to import its exports.
4. **Show the numbers** holds every point of every client with evidence in a table, to one decimal.

![How the score works opened, over the score drivers, at 1440 px, dark theme](../images/home-1440-drivers-dark.png)

## Score over time with few reports

A line joins two stored reports or more of the same client; nothing is drawn that is
not stored. When a range holds few reports, the chart says so instead of drawing an
empty plot:

- Each client drawn (up to six) keeps its own mark shape (circle, square, diamond and
  so on) and dash, and the legend counts the reports of each client in the range.
- A client with one report in the range is one larger mark in a dashed ring, and a note
  above the drawing names it ("... have one report in the last 90 days, so they are
  drawn as ringed marks without a line"). With one report per client the note says
  there is no line yet and invites the 90-day range.
- A line that enters from a report before the range starts at the left edge with no
  mark there, and the note names that report and its date.
- Switching every client off in the legend says so and how to bring a line back.

![Needs work and Score over time at 1440 px, light theme](../images/home-1440-score-over-time.png)

## Clients: the list

Open **Clients** in the Work group. A client with a report shows the posture of its
last report and the controls at that report as pills with counts; a client without one
shows **No report yet** and "Make a report to see the controls by status". Every row
has the newest evidence with its age (or **No evidence yet**) and, under **Go to**, the
links **Checklist**, **Evidence** and **Reports**; the name of the client opens its
overview.

![The clients list at 1440 px](../images/clients-1440.png)

- A chip per band (**Strong** to **Insufficient evidence**) counts the clients in that
  band of their last report and narrows the list to them; a band with no client has no
  chip. Clients without a report are under **No report yet** in the first row.
- **Search by name** (the list has its own search, so the top bar shows none here; the
  / key goes to it) and the chips **All clients**, **Needs work**, **No report yet** and
  **No evidence yet** filter the list; the headings sort it; **Comfortable** and
  **Compact** change the density. Fifty clients make a page.
- Every filter in use is a chip under **Filtered by**; press its cross to remove it, or,
  with two or more in use, **Clear all filters**.
- With script, a select box on every row chooses clients for **Make reports**,
  **Download as CSV** and **Delete** in a bar at the foot of the window
  ([9. Bulk actions](09-top-bar-filters-and-bulk-actions.md#bulk-actions-on-the-clients-list)).
- Below 1024 px the rows are cards, two to a row from 768 px and one on a phone.

![The clients list at 768 px (tablet view)](../images/clients-768.png)

![The clients list on a phone at 390 px](../images/clients-390.png)

## Add a client

1. Press **Add a client** at the top of the list, or use the card at its bottom.
2. Type the **Client name** as it should appear on reports and press **Add client**.
3. The client opens on its overview, ready for its first import
   ([3. Import evidence](03-import-evidence.md)).

## The overview of a client

The overview opens with the name of the client (the breadcrumb above it leads back to
**Clients**), the two actions **Review what changed or needs a look** and **Prepare a report**, and
the tabs **Overview**, **Checklist**, **Evidence and imports**, **Exceptions**,
**Reports** and **Export history** on a line under the name. On a phone the tabs are a
strip that scrolls sideways, with a chevron at its edge while more tabs lie beyond it.

![The overview of a client at 1440 px, light theme](../images/client-overview-1440.png)

- The period picker at the top has two date fields, **The period starts** and **The
  period ends**: the period a report would cover, by default the last full calendar
  quarter, at most 401 days counting the first and the last day, and never ending in
  the future. **Show this period**
  reloads the page for it. The evidence is always read as it is today.
- **Where the client stands** is the posture ring with the band, the coverage, the
  exports to refresh, the sources **Not imported yet** (shown only when a source has
  never been imported) and the change since the last report, with the summary sentence
  the report would print.
- **Controls by status** is the bar and the four pills; **Open the checklist** leads to
  every control with its evidence.
- **Needs work** lists the controls to fix first for this client.
- **Coverage by domain** holds the stage of the domain keep (hidden until **Show the
  3D view** is pressed), one block per domain as wide as its weight in the score and
  built of its controls in layers by status, above one bar per domain with its weight
  and score. A segment of a bar opens the checklist narrowed to
  that domain and status ([8. Scenes](08-scenes-rail-and-explorer.md#the-domain-keep-on-a-client-overview)).
- **How fresh is the evidence?** says how many sources need a fresh export and, apart,
  how many have never been imported, with a link to the evidence page, which lists
  every source with its age. A new client, whose sources have never been imported,
  reads "N sources have never been imported" and is not told it needs a fresh export.
- **Recent changes** holds up to the ten newest entries of the audit trail that changed
  this client, its evidence, its exceptions or its reports (the entries of the nightly
  retention purge are not listed), beside **Coverage by domain** (pictured: on this
  client it names only `revrook-admin`).

Next: [3. Import evidence](03-import-evidence.md).
