# Design system

The web interface is drawn by a few stylesheets on top of the vendored Pico CSS, which
is kept only as a reset and for element defaults. `base.html` links the stylesheets of
the shell on every page, in this order: `app/static/vendor/inter/inter.css` (the
project's own file with the `@font-face` rules of the vendored Inter files), Pico CSS
(`app/static/vendor/pico/pico.min.css`), then `app/static/css/revrook.css` (the tokens,
the shell and the components), `revrook-layout.css` (layout corrections of the shell,
the tables and the control drawer), `charts.css`, `scenes.css` and `revamp.css` (the
layer described under The keep); `ASSET_FILES` of `app/ui/brand.py` lists them. A page
that needs more links its own after them: Home `drivers.css` and the clients list
`filter-chips.css` and `bulk-actions.css` (both listed in `app/ui/brand.py`), the
Evidence Explorer `evidence-explorer.css` (listed with its scripts in `EXPLORER_ASSETS`
of `app/ui/explorer.py`). There is no build
chain, the typeface (Inter) is served by the installation itself, nothing is loaded
from outside the installation, and no page of the interface carries an inline style or
script ([docs/security.md](security.md)). The report preview is the exception: it is
the report file itself, with its own inline `<style>` and a `style` attribute, under
a policy of its own that allows inline styles and `data:` fonts and images and nothing
else (`PREVIEW_POLICY` in `app/ui/reports.py`). This page records the tokens, the shell
and the components so that every page is built from the same parts.

## What it is for

A small MSP owner opens revrook to see where each client stands and to prepare the
evidence a client, an insurer or a quarterly review asks for. The interface is calm,
dense and readable: charcoal and white with one violet-blue accent, status always as
an icon and its words, and motion only where it says something: a page change, an
arrival, the score (Motion, under Tokens).

Every signed-in page of the app shell has a top bar with the breadcrumb trail, the
search, the theme button and the account menu (see The shell below); the clients list
leaves out the search of the bar, since it has its own, and a report preview is the
report file, with no top bar. The page title, its purpose and the one primary action
stand on the page under the bar. The rail on the left carries the brand
lockup and the navigation, with a 3 px violet-blue mark on the current page; it is a
light stone in the light theme and a near-black in the dark one. Signed-out pages show
the charcoal as a panel with the stacked lockup next to the form; from 1024 px the
words of the panel are one column of 24rem in the middle of it, read from the left.

## Tokens

Colours. The five brand colours keep their values in both themes: no theme block
redefines them. Inside some parts a rule points one at another token: stone, gray and
white in the rail, and the gray on the sign-in panel and in the head of the report
sheet (`revamp.css`, see the table). Rules draw with a role (what the colour is for)
or a derived token, so the dark theme redefines the roles and nothing else. Charcoal
and the accent are never text, and white and charcoal never a surface, except the
accent face of a primary button (the one rule that keeps the brand accent in both
themes) and the charcoal ground of a scene stage (`scenes.css`,
`evidence-explorer.css`); white and stone are text on dark or accent grounds (button
faces, the skip link, the sign-in panel, tooltips). `tests/test_brand_contrast.py` checks every pair of
`revrook.css` in both themes, `tests/test_theme.py` the recorded values and the switch.

| Token | Light | Dark | Role |
| --- | --- | --- | --- |
| `--rv-charcoal` | `#2d2f3a` | same | Brand: the value of text, rail, ink and focus in the light theme |
| `--rv-accent` | `#4c5bd4` | same | Brand: the face of a primary button in both themes; links and marks in light |
| `--rv-stone` | `#d9d6cf` | same | Brand: the words of the sign-in panel; the strong line in light. In the rail it is set to `--rv-rail-ink` |
| `--rv-gray` | `#8a8f98` | same | Brand: the border of a field (3.25 to 1 on the white of the field, 5.0 to 1 in dark). Its own value is never text: in the rail it is set to `--rv-link` and on the sign-in panel to `#8b97f2`, the colours of the "rook" of the wordmark there |
| `--rv-white` | `#ffffff` | same | Brand: text on ink, on a button face and on the sign-in panel; the surface in light. In the rail it is set to `--rv-rail-strong` |
| `--rv-text` | charcoal | `#e6e7ec` | Text on the surface and the canvas; chart lines and the quote rule |
| `--rv-text-secondary` | `#5a5e6b` | `#aab0bd` | Secondary text, on the surface, and on the canvas in the head of a table and the key of the top-bar search; the dashed border of the import area |
| `--rv-surface` | white | `#1e2028` | The page and every surface that carries status text |
| `--rv-canvas` | `#f4f3ef` | `#272a34` | Table headers, code, the import area and toolbars |
| `--rv-line` | `#e4e2db` | `#3a3e4b` | Borders and dividers |
| `--rv-line-strong` | stone | `#4d5261` | Decoration: dashed borders, the underline of a link, the track of the busy indicator, the ticks of the gauge, the axis of the exception horizon, the track of the report dial and the thumb of a scrollbar; never a graphic that carries meaning, and the boundary of one control only, the removable filter chip of the clients list, whose words name it (`filter-chips.css`; 2.09 to 1 on the dark surface) |
| `--rv-mark-edge` | `rgba(255, 254, 245, 0.7)` | same | The thin edge round the rook mark of the brand lockup (no tile): the cream of the approved logo files, so the black head stays apart from a dark rail or the sign-in panel |
| `--rv-rail` | charcoal | `#15161c` | The sign-in panel; the rail rules of `revrook.css` draw on it, and in the rail of the app shell it is set to `--rv-rail-ground` |
| `--rv-charcoal-deep` | `#22242d` | `#0e0f13` | The pill of the current page in the rail rules of `revrook.css`; in the rail it is set to `--rv-rail-current` |
| `--rv-charcoal-soft` | `#3a3d4b` | `#2a2d38` | The pressed theme button and the edge of the theme pill and of the edition badge in the rules of `revrook.css`, the letter of a user on Settings; in the rail it is set to `--rv-rail-hover` |
| `--rv-stone-dim` | `#a9a69e` | same | Group labels in the rail rules of `revrook.css`; in the rail it is set to `--rv-rail-quiet` |
| `--rv-ink` | charcoal | `#5563dc` | A pressed or hovered control with white words: button hover, the selected chip, the skip link, step numbers |
| `--rv-link` | accent | `#8b97f2` | Links and words in the accent |
| `--rv-primary` | accent | `#8b97f2` | Marks and lines in the accent: the current-page mark, sparklines, checkboxes, the violet rule of the sheet |
| `--rv-score` | charcoal | `#e6e7ec` | A score and its charts: the posture ring arc, the Home gauge arc, the earned share of the score drivers and the active sparkline mark. One colour per meaning: the indigo stays for links and buttons. The keep panel and the scene cards (`.rv-keep`, dark in both themes) set it to `#e6e7ec`, the report sheet to charcoal; the arc reaches 3 to 1 on its track in both themes |
| `--rv-accent-deep` | `#3a47b5` | `#aeb7f6` | Links on hover |
| `--rv-accent-tint` | `#eceefa` | `#2b3050` | The import area while a file is dragged over it |
| `--rv-focus` | charcoal | `#ffffff` | The focus ring, in the rail too; white on the sign-in panel and on a keep surface in both themes |
| `--rv-danger-fill` | `#b3261e` | same | The face of a danger button, white words in both themes |
| `--rv-veil` | charcoal at 55 % | black at 60 % | Behind a dialog and the control drawer |
| `--rv-status-protected` | `#1b6e3c` | `#4fbf7a` | Protected, with an icon, on the surface or on its tint in a status pill |
| `--rv-status-needs-attention` | `#8a5a00` | `#e0a93c` | Needs attention, with an icon, on the surface or on its tint in a status pill |
| `--rv-status-not-protected` | `#b3261e` | `#ff8a80` | Not protected, with an icon, on the surface or on its tint in a status pill |
| `--rv-status-not-checked` | `#5a5e6b` | `#aab0bd` | Not checked and not applicable, on the surface or on its tint in a status pill |

The layer `revamp.css` adds these tokens, with the same light, dark and system blocks:

| Token | Light | Dark | Role |
| --- | --- | --- | --- |
| `--rv-rail-ground` | `#f1efe9` | `#181920` | The ground of the rail: a light stone, a near-black |
| `--rv-rail-ink` | charcoal | stone | The words and icons of the rail |
| `--rv-rail-quiet` | `#5a5e6b` | `#a9a69e` | The group labels of the rail |
| `--rv-rail-strong` | `#1f2029` | `#ffffff` | Strong words in the rail |
| `--rv-rail-hover` | `#e4e2db` | `#262833` | A link of the rail under the pointer |
| `--rv-rail-current` | `#ffffff` | `#2d3040` | The pill of the current page in the rail |
| `--rv-rail-line` | `#dcd9d1` | `#2a2d38` | The edge of the rail |
| `--rv-keep` | charcoal | `#111218` | The keep: the panel of Home, the scene cards and the card round the report sheet, dark in both themes |
| `--rv-keep-raised` | `#32343e` | `#1b1c24` | The canvas and the fields inside a keep surface |
| `--rv-tint-protected`, `--rv-tint-needs-attention`, `--rv-tint-not-protected`, `--rv-tint-not-checked` | `#e7f2eb`, `#faf0da`, `#fbe8e6`, `#ececef` | `#1b3225`, `#382c12`, `#3c2123`, `#2a2d38` | The soft fill of a status pill, behind the words in the status colour |
| `--rv-radius-card` | 14px | same | The corners of a card, a table, a ledger and the keep panel |
| `--rv-shadow-ledger` | a soft charcoal shadow | a deeper black one | The ledger of Home and the verdict ledger of a page |
| `--rv-scene-ground` | the keep inside the keep panel | same | The ground a scene draws on (`scenes.js` reads it from the stage; elsewhere the brand charcoal) |

Inside a keep surface (`.rv-keep`) the roles take their dark values in both themes,
so every rule there still reads `var(--rv-text)` on `var(--rv-surface)`.

Rules `tests/test_brand_contrast.py` enforces on `revrook.css`: every rule that sets a
text colour also sets its background; no rule draws text in charcoal or the accent,
or a surface in white or charcoal, and the accent face of a button is the one surface
in the accent; gray is never text on the surface or the canvas; the link colour is
never text on ink; the status colours and secondary text are text on the
surface only; the dark block redefines roles only, and the block for the system theme
holds the same values. A status is never shown by colour alone: that is a design rule
every page follows, and this test does not check it. The one rule of `revrook.css`
that names gray for text, the "rook" of the wordmark on the rail and on the sign-in
panel, it checks only with the gray of `revrook.css`; `revamp.css`, which the test
does not read, sets the token to a link colour on both grounds. The other stylesheets
are not read by it: there a few rules set a text colour alone (the breadcrumb of the
top bar, the head of the sources table, the keep), the status words of a pill sit on
their tints (`tests/test_revamp.py` checks those pairs), and secondary text also sits
on the canvas (the head of a table, the key of the top-bar search).

Type: Inter, one family for the words of every page, so a page looks the same on every
machine. It is the variable upright face with the weight and optical-size axes (the
large sizes draw with its display shapes), self-hosted in `app/static/vendor/inter`:
the two font files are under the SIL Open Font License 1.1
([docs/licences.md](licences.md)), and `inter.css`, the project's own file, holds their
two `@font-face` rules. The Latin file is 73 KB; a browser fetches the Latin Extended
file only for a page that needs it. The system stack (`system-ui`, `-apple-system`,
Segoe UI, Roboto, Helvetica Neue, Arial, sans-serif) stays behind it for any other
script and while the file loads. Code, hashes and digests use the monospace stack
(`ui-monospace`, SFMono-Regular, Menlo, Consolas, monospace). A table draws its figures
at one width (`tabular-nums`), headings break into lines of like length, and the
selection, the caret and the scrollbar take the colours of the page. A page title is
28 px at every width; the 40 px step is for a figure. Six sizes, as tokens in
`revrook.css`: `--rv-fs-xs` 12, `--rv-fs-sm` 14, `--rv-fs-md` 16, `--rv-fs-lg` 20,
`--rv-fs-xl` 28 and `--rv-fs-2xl` 40 px. Every font size of every stylesheet is one
of them (`tests/test_design_system.py`), except the body (15 px, the base the others
are read against), SVG text, sized in the units of its viewBox (the ring values, the
charts, the review horizon), and the resets `0`, `100%` and `inherit` (the wrapped
navigation below 1024 px sets `0` so the spaces between its items take no room; every
link sets its own size); the text wordmark is bold Helvetica or Arial. The reports have
their own sizes (`app/reports/templates`) and the same typeface, carried inside each
file ([the PDF of a report](reports.md#the-pdf-of-a-report)).

Spacing 4, 8, 12, 16, 24, 32 and 48 px. Radius 8 px on controls and 14 px on cards,
tables and ledgers (`--rv-radius-card`). Three elevations: a card (`.rv-card`) has
none; `--rv-shadow-1` lifts small raised parts such as the pill of the current page in
the rail, and the score-driver cards of Home and their summary (`drivers.css`);
`--rv-shadow-ledger` the ledger of Home and the verdict ledger of a page; and
`--rv-shadow-2` what floats over the page: dialogs, the control drawer, menus and
tooltips, the bulk bar and its result, the report sheet and the card that stands over a
scene (`scenes.css`).

Motion. Three speeds have a token each. Feedback: hover, focus and a pressed
control, 150 ms ease-out (`--rv-motion`). Arrival: something that enters or changes
place, 320 ms on a curve that starts fast and settles (`--rv-motion-enter`,
`--rv-ease-out`): the control drawer as it opens, and a list that opens a page (the
stat cards of Home, the rows of a Needs work list), row by row. The focal moment,
720 ms (`--rv-motion-focal`): the arc of the gauge of Home and of the large ring of a
client draws from nothing to its value once (the rings of a table row do not), and the
domain bars of Home and of the client overview and the bar of Controls by status grow
from their left end, the domains 40 ms apart. A chart answers in 120 ms (a tooltip, a segment
that steps back) and a swapped drawing rises in 180 ms (Charts, below); `charts.css`
writes these as plain durations, with no token. A loading skeleton pulses and the busy
indicator turns while they are shown. A page change cross-fades the page column in
about 220 ms while the rail and the top bar stay where they are (`@view-transition` in
`revamp.css`, a plain 220 ms with no token; a browser without view transitions
changes page at once). A browser decides that when it meets `<body>`, so `base.html`
links `js/page-change.js` without `defer` after the stylesheets: the parser then waits
for them. That file runs one thing: a report preview is the report as the client gets
it, with no rule of ours, so the page that is left for it cuts the page change itself
(`pageswap`); the browser would otherwise cut it on arrival and write an exception to
the console of the preview. Under `prefers-reduced-motion` every animation and
transition is cut and the page change is not animated; nothing is hidden until an
animation runs, so a page without motion is the same page.

## Themes

Light, dark, or the theme the system prefers. The root element carries the choice as
`data-theme` (`light`, `dark` or `system`, the default) and the `color-scheme` meta
follows it, so form controls and scrollbars match. The stylesheet holds the light
roles in `:root`, the dark roles in `:root[data-theme="dark"]`, and the same dark
roles in `:root[data-theme="system"]` under `prefers-color-scheme: dark`; the server
renders the attribute, so a page is never drawn in one theme and repainted in
another. Dark is a variant drawn from the brand charcoal, not an inversion: the rail
is a near-black, the page is a blue-charcoal, the canvas lifts above it,
the shadows deepen and the veil darkens; the accent face of a button keeps the brand
accent, while links, marks, rings and sparklines take a lighter accent that reaches
4.5 to 1 on the dark surface. Every status keeps its icon and words in both themes.

The Pico variables are mapped to the roles in `:root`, and once more in
`revrook-layout.css` for `:root[data-theme]`: Pico writes its own light values for
`:root:not([data-theme="dark"])`, a rule of higher rank than `:root`, which would keep
the text, surfaces and fields Pico draws in their light values when the system theme
shows dark. The second mapping has Pico's rank and comes later, so the roles win
whatever the theme; `base.html` always names one. It also gives the border of a field
the gray (`tests/test_brand_contrast.py`).

On the signed-in pages the switch is one icon button in the top bar (`_topbar.html`,
the sun or the moon) that posts the other theme. On the signed-out pages it is a form
of three real buttons (`_theme.html`), Light, Dark and System, with the sun, moon and
monitor icons, beside the edition badge; the pressed one carries `aria-pressed="true"`.
A button posts
the form to `/theme` (`app/ui/site.py`); with script, `revrook.js` applies the theme
the moment the button is pressed and htmx posts the form with nothing swapped (the
server answers 204), and without script the page comes back in the new theme. The
choice is kept on the user row (`app_user.theme`, revision 0006, `app/theme.py`) so
that it follows the person to every browser, and mirrored in the `rv_theme` cookie (a
year, HttpOnly, SameSite=Lax, Secure under https) so that the sign-in page is drawn
in the same theme. Signed out, the switch sets the cookie only and the way back is
the sign-in page. With script, a post the server refuses (403 when the session ended,
422 for a value it does not know) or that fails puts the theme back to the one in use,
since nothing was remembered. The brand is the same lockup in both themes (The shell).

Non-text contrast. The boundary of a control (the border of a field against the
field, the focus ring, the mark of a checkbox) and a graphic that carries meaning (the
arc of a posture ring, against the surface and against its track, the sparkline, the
segments of a bar) reach 3 to 1 against what they sit on in both themes;
`tests/test_brand_contrast.py` lists those pairs. The track of a ring is drawn in the
line colour (`--rv-line`, about 1.3 to 1 on the light surface and 1.5 to 1 on the dark
one) and reaches 3 to 1 only when the evidence is too thin for a score, where it takes
the secondary text colour. The strong line is decoration and is kept out of them.

## The shell

Nothing shifts between two pages: a page change is animated, so a shift of a few
pixels would show. The room of the scrollbar is kept on every page
(`scrollbar-gutter: stable` on the root), so a page too short to scroll stands where a
long page does. The name of a client keeps the height of a button (38 px) whether
actions stand beside it or not, so the tabs under it stay where they are from one page
of a client to the next. The parts a page change keeps in place are the rail, the top
bar, the name of a client with its actions, its tabs, every row of the checklist (named
after its control) and every row of the clients list (named `client-` and its id, from
`data-part`): a sort, a search, a band or a page of the list moves the rows that stay.
A name must be unique on its page, or the browser cuts the whole page change. The
control drawer arrives in 320 ms on the arrival curve.

`app/ui/templates/base.html` draws one of two shells. A page rendered with a `user` in
its context gets the app shell: the rail (`header.rv-header`) with the brand lockup, the
"Community Edition" badge and the grouped navigation of `_nav.html`; then the page
column with the top bar, the stale-worker banner and `main.rv-content`. No page carries
a footer: the disclaimer is printed in the reports. From 1024 px the rail is a 248 px
sidebar that stays in view. Below 1024 px it is a bar above the page, and its
navigation wraps onto as many rows as it needs, so no link is ever hidden behind a
button or out of view: the lists of the groups flow inline, so a group can share a row
with the next one, and the font size of the list is 0 so the spaces between the items
take no room (every link sets its own size). Below 600 px the bar drops the edition
badge and the links drop their icons and take 8 px by 10 px of padding, so the eight
fit in two or three rows.

The client tabs (`div.rv-tabs-strip`) wrap from 600 px. Below that they scroll
sideways: the strip fades the last visible tab into the surface at the right edge, so a
person sees that it goes on (the 48 px fade reaches its colour within 20 px, and the
strip ends in 48 px of space, as wide as the fade), and a chevron beside the fade says
that more tabs follow. `revrook.js` marks the strip `data-scroll-end="true"` while
nothing lies to the right of what is in view, which hides the fade and the chevron;
without the script they stay. A tab that keyboard focus scrolls into view stops 48 px
clear of the edge (`scroll-padding`). The wrapping navigation is in `revamp.css`, the
fade in `revrook-layout.css`.

The top bar (`_topbar.html`) opens the page column of every signed-in page,
above the stale-worker banner: the breadcrumb of the page on the left; on the right the
search of the clients, the theme switch and the account menu, on the surface with a
hairline under it. The clients list has its own search (`#q`), so there the bar leaves
its search out, and the / key goes to the list's search instead. The theme switch is one icon button (a sun in the dark theme, a moon
in the light one) that posts the other theme to `/theme`; `revrook.js` applies it at
once and, under "system", works out which theme is showing. The account menu is a
`details` element (`#account-menu`), so it opens without script; its panel names the
person (picture or initial in a circle, `_avatar.html`), links **Account**,
**Settings** and **Glossary**, and holds the sign-out form; `revrook.js` closes it on Escape or a click
outside. The **Account** page (`app/ui/account.py`) sets the display name, the picture
(PNG, JPEG or WebP up to 512 KB; `revrook.js` draws a larger one smaller in the browser
before it is sent; recognised by its first bytes and served back only as
one of those types from `/account/picture/<id>?v=<version>`), the password (the current
one is checked first) and the theme. The page title stands on the page itself under the
bar: there is no band behind it and no battlement edge. The trail is made by
`breadcrumb_trail` (`app/ui/breadcrumbs.py`, a template global) from what the page
already has in its context: Home alone on Home; Home and the place of the rail (`nav`)
elsewhere; on a page of one client Home, Clients, the client, its tab (`section`; the
Overview adds no step of its own) and, deeper, the page itself (`crumb_leaf`: the control id on the control page, "Report of"
and the pack date on a made report); a refusal is Home and its title. Every step but
the last is a link; the last is the page, a `span` with `aria-current="page"`, and a
chevron icon (hidden from assistive technology) stands between the steps. The nav is
labelled Breadcrumb and the bar is not a `header`, so the rail stays the one banner of
the page. The search is a plain GET form in a labelled `search` element (the landmark;
Pico draws any `[role=search]` as one joined pill) to the clients list with its `q`, so it works without script and finds the same clients the list's
own search does; no new endpoint. From anywhere outside a field or an open dialog,
the / key moves focus to it (`revrook.js`, `aria-keyshortcuts="/"`), and from 1024 px
the key is shown inside the field. The bar scrolls with the page: a sticky bar would
cover the focus of a field under it. Below 768 px the search, the theme switch and the
account menu take a row of their own under the trail, and a long client name wraps;
nothing in the trail is cut with an ellipsis. Its rules are in `revrook-layout.css` and
`revamp.css`.

A page without a `user` (sign-in, first run) gets the signed-out shell: the charcoal
panel with the stacked lockup and three lines about the product on the left, the
lockup in a row, the badge and the form on the right. Below 768 px the
panel becomes a short band above the form.

The brand lockup (`_brand.html`, `{{ b.lockup(brand_files) }}` or
`b.lockup(brand_files, "stack")`) is the rook mark, on no tile, beside, or above,
the wordmark as text (rev and rook, bold Helvetica or Arial). The mark is the approved
`logo-mark-512x512.png`, drawn on nothing and shown on nothing: a thin cream edge
(`.rv-mark-img`, `--rv-mark-edge`) keeps the black head apart from a dark ground, and
the lockup sits on the rail, on the sign-in panel and on the surface of either theme;
the composed logo files carry a charcoal surround that would show as a box on the rail
of the dark theme, so they are not drawn. The mark is 40 px in the bar, 48 px in the
rail, 40 px in the signed-out header (44 px from 768 px) and 72 px, then 128 px from
768 px, on the panel. The wordmark is 28 px in the rail and on the panel and 20 px in
the bar; rev takes the ink of its ground and rook a link colour (in the rail
`--rv-rail-ink` and `--rv-link`, on the panel stone and `#8b97f2`, on the surface the
text and link colours). Below 600 px the bar shows the mark alone, and the signed-out
header does so below 1024 px, where it shares its line with the badge and the theme
switch beside the panel (which still carries the whole lockup). Without the mark file
the wordmark alone is the brand.

A page marks where it is with `nav` in its context: `home`, `clients`, `imports`,
`profile-editor`, `integrity`, `explorer`, `settings` or `system` (the rail), or
`glossary` or `account` (not in the rail). The link of that page carries
`aria-current="page"` and the violet-blue mark. The rail holds eight links in three
groups: Work (Home, Clients), Evidence (Import evidence, the profile editor, the
integrity check and the Evidence Explorer, its icon the cube) and Administration
(Settings, System). The Glossary is a link of the account menu; the head of a client's
evidence page also links that client's evidence wall in the Evidence Explorer ("Open in
Evidence Explorer", `?client_id=`).

The rail fold (`_rail.html`). From 1024 px one button at the top of the rail folds it
to its icons: a 72 px rail with the mark and one icon per link, so a wide table, a chart or a
scene gets the room (the theme switch and the account menu are in the top bar). The
words of every link stay in the page for
assistive technology (hidden the way the `rv-sr-only` heading is), each icon carries
its words as a tooltip (`title`, drawn by the server when the rail comes back folded
and set by `revrook.js` the moment it folds), the current page keeps its mark and the
button says what it does (`aria-label`, `aria-expanded`). It
is a real form that posts to `/rail` (`app/ui/site.py`): without script the page
comes back with the rail as chosen; with script `revrook.js` folds the rail the
moment the button is pressed and htmx posts the form with nothing swapped (the server
answers 204; a refused or failed post opens the rail again, since nothing was
remembered). The choice is a browser preference kept in the `rv_rail` cookie (a year,
HttpOnly, SameSite=Lax, Secure under https; `app/theme.py`, `RAILS`), read by
`render` into `rail` and drawn as `data-rail` on the body, so a page is never drawn
open and folded afterwards. Below 1024 px the rail is a bar and the form is not
drawn. Its rules are in `revrook-layout.css`.

Icons come from the macro in `app/ui/templates/_icons.html`:
`{% import "_icons.html" as i %}` then `{{ i.icon("clients") }}`. Every icon is an
inline stroke drawing in the current colour, hidden from assistive technology, with
the words next to it carrying the meaning. An icon has one of four named sizes, so
the icons of a kind are the same size on every page (`--rv-icon-sm` to
`--rv-icon-xl`; `tests/test_icons.py`): `sm` (18 px) inside a button, a pill or a
field (sign out, add, search, the theme switch); `md` (22 px, the default) beside a
line of text (the navigation, list markers, the marks of the sources); `lg` (36 px)
the mark of a card (the import area, a small empty state, the drawer); `xl` (48 px)
the mark of an empty state that fills a page or a section. A number is never passed.
The marks of the evidence sources (`i.source_mark(code)`, `source_icon` in
`app/sources.py`) are the icon of the source's family (cloud, devices, backup,
network, training, leavers, mail, globe, list) in a canvas tile beside the name, on
the sources table of the evidence page, in the list of supported exports of Import
evidence and among the integrations of the home empty state; never a vendor logo. Add an icon there, never as an image file
or a data: URL: the content security policy (`default-src 'self'`) blocks `data:`
images, so the control icons of Pico (select arrow, date picker, checkbox mark), which
are such images, would draw blank. The stylesheet switches every Pico icon variable off and shows the
native controls instead, with `accent-color` for checkboxes and radios.

Static files and caches. The stylesheets and scripts of the shell are linked with a
version query: `?v=` followed by `asset_version()` of `app/ui/brand.py`, a 12-character
digest of the files of `ASSET_FILES` (the stylesheets, the scripts and the city models
the scenes load), read once at start-up. A browser, and any cache in front of
the installation, keeps a static file for hours; with the digest in the address a new
version of a file has a new address, so a page is never shown with the stylesheet of
the release before it. The brand files are not versioned: they are copies of the
approved assets and do not change between releases.

## Components

Page header: the title, one line of purpose and the actions of the page.

```html
<div class="rv-page-header">
<div><h1>Clients</h1><p class="rv-page-purpose">Every client, the posture of its last report and the age of its newest evidence.</p></div>
<div class="rv-page-actions"><a role="button" href="#add-client">{{ i.icon("plus", "sm") }}<span>Add a client</span></a></div>
</div>
```

Buttons: a bare `<button>` is the one primary action of a form; `rv-button-quiet`
for the secondary action; `rv-button-danger` for a deletion, always next to a
confirmation; `rv-button-small` in table rows; `rv-button-block` on the sign-in form.
Group them in `<div class="rv-actions">`.

Fields: one `div.rv-field` per control with a `<label for>`, the control, and
`small.rv-help` or `small.rv-field-error` named by `aria-describedby`. Put two short
fields side by side in `div.rv-field-row`. Checkboxes and radios sit in
`label.rv-check`. Selects and date fields are native controls.

Tables: a plain `<table>` with a `<caption>`, `<th scope="col">` in the head and
`<th scope="row">` for the first cell. The head is sticky, rows show a hover colour,
and `rv-numeric` aligns numbers. Wrap a wide table in `div.rv-table-scroll`.

Cards and stats: `div.rv-card` with `h2.rv-card-title` and `p.rv-card-subtitle`;
several cards in `div.rv-grid`. A stat card holds `span.rv-stat-value` (40 px, tabular
numbers) and `span.rv-stat-label`.

Status: the macro in `_status.html` renders `<span class="rv-status-protected">` with
the icon and the words, drawn as a pill. The same class on a `<p>` with
`role="status"` or `role="alert"` is a message strip with the colour as its left rail.

Alerts: `div.rv-alert` with `p.rv-alert-title` and text; `rv-alert-success`,
`rv-alert-warning` and `rv-alert-danger` change the rail. Form errors use
`_errors.html`.

Empty state: `div.rv-empty` with its `xl` icon (`lg` in `rv-empty-small`),
`p.rv-empty-title`, `p.rv-empty-text` and the one action that fills it. It says what to do first, never only that nothing is
there.

Import area: a `label.rv-dropzone` around the file input. The input covers the whole
area, so dropping a file on it or clicking it works without script;
`app/static/js/revrook.js` adds the drag-over colour and writes the chosen file names
into `output.rv-dropzone-file`.

```html
<label class="rv-dropzone">
{{ i.icon("upload", "lg") }}
<span class="rv-dropzone-title">Drop the exports here, or choose them</span>
<span class="rv-dropzone-hint">CSV or JSON, up to {{ max_files }} files and {{ max_megabytes }} MB in all.</span>
<input id="files" name="files" type="file" accept=".csv,.json,text/csv,application/json" multiple required>
<output class="rv-dropzone-file" aria-live="polite"></output>
</label>
```

That is the import area of Import evidence: up to 20 files, and the size limit of the
installation (`IMPORT_MAX_BYTES`, 20 MB by default). The profile editor takes one CSV
file (`name="file"`).

Confirmation: an inline `details.rv-confirm` whose `<summary>` is the quiet button
and whose `div.rv-confirm-body` holds the question, the field to type the name where
one is required, and the danger button. It opens without script. A page that needs a
full stop uses `dialog.rv-dialog`, rendered closed and opened as a modal by its script
(`showModal()`, as the bulk actions of the clients list do); its actions sit in
`div.rv-dialog-actions`.

Loading: `span.rv-skeleton` for a block that is still coming and `span.rv-busy` next
to a button that is working. htmx swaps keep `aria-busy`.

Toolbar: `form.rv-toolbar` is a canvas band that holds the controls of a list or of a
period: `div.rv-toolbar-search` (an icon over a search field and its button),
`ul.rv-chips` of `a.rv-chip` links (the one that applies carries
`aria-current="true"`; a count sits in `span.rv-chip-count`) and `p.rv-toolbar-note`
for one line of context. Every text inside the band declares the canvas as its
background, so a label never shows as a white box on it; secondary text is not used
there. Chips also make the pager (`div.rv-pager[role="navigation"]`, with
`span.rv-chip.rv-chip-off` for the way that does not exist).

Client header: `_client_nav.html` draws the header of every page of one client: the
name (the breadcrumb of the top bar is the way back to the list), the actions the page
gives in `client_actions`
(a path without its leading slash, the text and whether it is the primary one) and
the tabs. A page that gives no actions renders the name and the tabs alone.

## Dashboard

Home (`app/ui/templates/home.html`, data from `app/ui/home.py` and the pure functions
of `app/ui/dashboard.py`) is the page an MSP owner opens every morning: which client
needs work today, and what changed. It is read-only. Every number comes from the same
views, labels and stored snapshots as the client pages and the reports, so Home never
says something a report would not say.

Its parts, in order:

- Four stat cards: clients, controls protected, controls that need work, exports to
  refresh. Each shows the number and its context; controls protected and controls
  that need work also show the change against the last stored report of every client
  that has one, and the first three a sparkline of the last twelve weeks
  (`.rv-stat`, `.rv-spark`): the clients one counts the clients that existed at the end
  of each week, by the date each was added; the other two sum the newest stored report
  of every client at that moment. The number is a link. The cards
  stand one to a row on a phone, two from 600 px and four from 1280 px, never three
  and one.
- Needs work (`#needs-attention`, `.rv-attention`): the five most urgent controls
  across every client (`HOME_ATTENTION` in `app/ui/home.py`; the client overview lists
  eight), gate controls first, then what is not protected, by weight, with how many
  there are in all and a link to the rest. Every row is the status pill, the control,
  the client and the reason beyond the status (old evidence, an open exception), and
  one action. The name of the control is text that takes the link colour when pointed
  at: the pill already carries the colour. The rows, like the stat cards above them,
  arrive one after the other, 35 ms apart, so the fifth row comes 140 ms after the
  first (`rv-arrive`, Motion under Tokens); with reduced motion they are in place at
  once.
- Score over time (`.rv-chart`, the body of the card in `_trend_chart.html`): one
  line per client from the stored reports of the last 7, 30 or 90 days, up to six
  (the clients with the newest reports), labelled at its end and told apart by its
  dash pattern and its mark shape (a label that the labels around it moved away from
  its line end is tied to it by a short leader, `line.rv-chart-leader`); every stored
  report is a mark on its line, a link to that report; a table under the chart
  carries every number, each date a link too. The chart is drawn twice (`ChartSize` in
  `app/ui/dashboard.py`, the `score_chart` macro of `_chart.html`): the wide drawing
  of 640 units, and below 600 px a narrow one of 320 units whose labels keep their
  size on a phone. The legend (`ul.rv-chart-legend`) names the clients under the
  narrow drawing; with script it shows at every width, as the row of series toggles.
  The range is a row of real submit buttons (`form.rv-range`, `?days=`).
  From 1280 px Needs work and Score over time share the first row, 7 to 5,
  stretched to one height; below that width each takes the full width.
- What moves the score (`#rookery`), the signature of Home: the client
  street, then the score drivers. Every score is out of a hundred, and
  `app/ui/drivers.py` splits those hundred points of each client into what it earns
  and what costs it the rest, with the arithmetic of the scoring engine and nothing
  else: a control earns `r x q x f` of its weight, and what it does not earn splits
  without a remainder into its status (not protected, partly met, not checked), the
  type of its evidence and the age of its evidence (the type stays empty in this
  version: manual artefacts and attestations are recorded but do not count in the
  score yet); a gate control that caps the score adds the points the cap
  holds back. The sums are exact fractions, so earned and lost add up to a hundred.
  The summary, folded under "How the score works" (`details#drivers-summary`), gives the mean over the clients with
  evidence in one sentence ("the most points go to ..."), a 24 px bar and the legend,
  each driver with what it means (each item of the legend is a grid with
  `align-content: start`, so its name and words stay at the top of the row whatever
  the length of its neighbour's words). Under it one card per client (`ul.rv-drivers`, the
  list the scene reads its offices from, with the same data attributes): the name, the
  score and the band, a 12 px bar, the driver that costs the most in words, the gate
  control that holds the score with a link to it, and the three controls that cost
  the most points, each opening the control drawer. "Show the numbers"
  (`#drivers-data`) holds every point in a table. A bar (`_drivers.html`, the `bar`
  macro, `app/static/css/drivers.css`) is an image whose label is every number in
  words: solid fills are a status, lighter fills the evidence, a dashed box the gate
  cap, so no driver is told by its colour alone. A client whose evidence is too thin
  has a dashed outline round its bar and "at least" before its score, the words of a
  lower bound, and a summary whose mean counts such a client says that the mean is a
  lower bound too; a client without evidence has no bar and the way to import one; when
  no client has evidence the summary is an empty state that says so.
- Controls by domain (`.rv-domains`): one stacked bar per domain across the whole card with
  the domain and its protected share above it, each segment a link to its row of the
  numbers, a legend of status pills, and every count in a table folded under "Show
  the numbers" (a column per status, Needs attention among them; `details.rv-chart-data`, the same fold as the chart; the table sits
  in `div.rv-table-scroll` so a narrow phone scrolls the table, never the page).
  From 1280 px it stands beside Recent changes, 7 to 5; below that width each takes
  the full width.
- Recent changes (`.rv-timeline`): the ten newest audit entries that changed a
  client, its evidence, its exceptions, its reports or the settings of the business
  (`EVENT_WORDS` in `app/ui/dashboard.py`), with who did it and when (the exact time on
  hover).

States: a fresh installation shows one empty state with the three first steps and
one action; a client without evidence shows "No evidence yet" and the way to import
an export instead of a bar; a client whose evidence cannot be read today is listed in a warning strip above
the dashboard instead of stopping it; the Needs work list and the chart each have
their own empty state that says what fills them, and the timeline says "Nothing has
changed yet."  The page is
rendered whole on the server: there is no part that loads later, so there is no
loading state to show.

Charts are inline SVG drawn on the server with the role tokens only: the sparkline
in the accent (`--rv-primary`), the earned part of a score bar in the score colour
(`--rv-score`), the lines in the text colour, the domain bars in the
status colours with the counts beside them, so nothing is told by colour alone. No
library, no image, nothing loaded from outside. How they answer the pointer and the
keyboard is the section Charts below.

## Charts

Every chart of the product is fed by data the application already stores, is drawn
on the server as SVG with a table of its numbers under it, and works without script:
a mark is a link to its report, a segment is a link to its list, a range is a GET
form, the title of a mark is its native tooltip. One first-party script,
`app/static/js/charts.js` (no chart library, nothing loaded from outside, same origin
under the content security policy; a range is fetched through the vendored htmx of the
shell), layers the interaction on what is in the page, with its rules in
`app/static/css/charts.css`, loaded after `revrook.css` and `revrook-layout.css` and drawn
with the role tokens only; the pure view models are
`app/ui/charts.py` and `app/ui/dashboard.py`, and `tests/test_charts.py` pins all of
it, each text pair of the chart stylesheet in both themes included.

The charts and what feeds each:

| Where | Chart | Data | Drills down to |
| --- | --- | --- | --- |
| Home, stat cards | Sparkline of the last twelve weeks (`.rv-spark`) | The stored reports and the clients that existed at the end of each week | The page the number leads to |
| Home | Score over time (`#trend`) | The stored reports of the last 7, 30 or 90 days (`Snapshot` rows, at most 400) of up to six active clients, the ones with the newest reports | The report behind each mark |
| Home | Controls by domain (`#domains`) | The live view of every client, controls by status | The row of the domain under "Show the numbers" |
| Client overview | Controls by status (`.rv-mix-bar`) | The live view of the client | The checklist narrowed to that status (`?status=`) |
| Client overview | Coverage by domain (`#domains`) | The live view of the client | The checklist narrowed to that domain and status (`?domain=`, `?status=`) |
| Evidence and imports | The Age column of the Sources table (`.rv-age-bar`) | The newest export of every source and the date it goes stale (`SourceRow`) | Nothing: the bar shows what its words say |
| Report builder | Score over time (`#history`) | Every stored report of the client, over 90 days, a year or all of them (`?span=`) | The report behind each mark |

How a chart answers:

- Tooltip: a mark of a score chart, a segment of a bar on Home or the client overview
  and a week of a sparkline carry `data-tip`, the exact values in words written on the
  server (`Mark.tip`, `SparkMark.tip`, the segment words of the template); the script
  shows them in one element
  (`.rv-tip`, rail-dark with white words in both themes, the first line bold) beside
  the mark under the pointer or the keyboard, and hides it on leave, blur and
  Escape. The element is fixed to the view, so a hidden tooltip near the right
  edge never widens the page, and a scroll or a resize moves it with its mark (a
  wheel that brings a mark under a still pointer keeps its tip). The same words
  are the `<title>` of a mark of the score over time and of a bar segment, so a
  screen reader hears them and the tooltip itself is hidden from it; the week marks
  of a stat card's sparkline have no `<title>`, because the sparkline's own label
  reads every week and its value (`Stat.spark_label` in `app/ui/dashboard.py`). A band chip of the clients list carries its words as a
  plain `title` (`BandCount.tip`); the age bar of a source has no tooltip, since the
  words beside it say what it shows.
- Keyboard: the marks of one chart are one tab stop (`data-roving`); Left and Right
  move between them, Home and End to the first and the last, Enter follows the link,
  and Up and Down are left to the page, so it still scrolls while a mark has the
  focus. A sparkline is one tab stop too (`data-spark`): Left and Right walk its
  weeks. A
  focused mark grows (a scale about its centre, whatever its shape) and takes the
  focus ring as a stroke that keeps its width
  whatever the stretch of a bar (`vector-effect: non-scaling-stroke`).
- Range: the row of buttons above a score chart (`form.rv-range`, the `range_form`
  macro) is a GET form whose pressed button (`aria-pressed`) is the range drawn.
  With script the button asks `data-fragment` (`/charts/trend?days=30`,
  `/clients/{id}/charts/history?span=365`, `app/ui/fragments.py`) for the body of
  the card through htmx and swaps it into `data-target` in place, then writes the
  range into the address (`replaceState`) so a reload keeps it; the card says
  `aria-busy` while it waits and the drawing that arrives rises into place once
  (`.rv-chart-enter`, 180 ms, off under `prefers-reduced-motion`). The script reads
  the answer from the request events of htmx, not from its promise: only a success
  is swapped in and remembered in the address; any other status (the page's
  response handling would otherwise swap a 422 or a 500 body in as an answer, as
  the control drawer wants), or no answer at all, leaves for the page with that
  range, as the form would. A fragment asked for as a page redirects to the page
  that holds the chart with that range; signed out it answers as every page does; a
  range that is not known is a 422.
- Series: the legend of the Home trend becomes a row of pressed buttons
  (`button.rv-series`); not pressed, the line, its marks and its rows are hidden in
  both drawings (the `hidden` attribute, since an SVG group has no such property),
  and a series switched off stays off when another range is swapped in. With every
  client switched off the card says so (`data-all-off`) and how to bring a line back.
  Each client of the legend shows the key of its line (its dash with its mark shape)
  and how many reports the range holds for it.
- Few reports: a line joins two stored reports or more of the same client, and
  nothing is drawn that is not stored. Each line has its own mark shape (circle,
  square, diamond, triangle up, triangle down, cross; the `marker` macro of
  `_chart.html`), so clients are told apart where no line is drawn. A client with
  one report in the range and none before it is one larger mark in a dashed ring,
  keyed by its mark alone in the legend, and a note above the drawing
  (`sparse_note`, `.rv-chart-note`) says it in words: "One report per client in
  the last 30 days, so there is no line yet", or names the clients with one report
  beside the lines. A line that enters from the report before the range
  (`continues_from`) starts at the left edge with no mark there; it is keyed and
  drawn as a line, and the note names the report it comes from and its date. On
  Home the note invites the 90-day range; on the report builder it counts the older
  reports outside the span. No report at all is the empty state of the card.
- Line labels: on the wide drawing each line is named at its end, in the margin of
  150 units right of the plot: a label starts 10 units in, and each of its lines keeps
  to 136 units. A name is fitted by the width it is drawn at, not by its number of
  characters (`app/ui/textfit.py`): the widths are those of DejaVu Sans Bold, wider
  than Inter and than the faces `system-ui` resolves to, so a line that fits them fits
  those too. The whole name on one line when
  it fits, else broken between its words onto two; a name longer still ends in
  "..." and carries the whole name as its title, as the tooltip and the table do.
  `charts.js` measures the drawn lines as well and shortens one a font still draws
  wider than its room. The drawing keeps its size; nothing runs past its edge.
- Announcement: after a range is swapped in, its summary (`data-chart-summary`: the
  range, the reports and the clients drawn) is read out through one polite live
  region, since focus stays on the pressed button.
- Drill-down: every link is a real address. A link into a folded table opens the
  fold and focuses the row; a segment of the overview opens the checklist with a
  third chip that names the narrowing (`a.rv-chip-narrowed`) and takes it away.
- Motion: 120 ms for a tooltip or a stepped-back segment, 180 ms for a swapped
  drawing, on a person's action only. On load the only bars that move are the domain
  bars of Home and of the client overview and the bar of Controls by status, which
  grow once from their left end (`rv-bar-in`, Motion above).
- Status: never colour alone. A segment carries its words in the tooltip, the title
  and the table, a band chip in its name and title; the age bars take the state token of the export
  as their fill with the state in words beside them, and the stale date as a mark in
  the secondary text colour, which reaches 3 to 1 in both themes
  (`tests/test_brand_contrast.py`).

## Scenes

Three pages carry a scene drawn in the browser: the client street of Home, the
domain keep of a client overview and the Evidence Explorer, its client ring and
the evidence wall of one client
([evidence-explorer-preview.md](evidence-explorer-preview.md)). Depth means the same
thing in every one of them: height is a measure, footprint is weight, status is shape
and colour together, and every word stays in the DOM. A scene adds a way of looking
at facts the page already shows and never replaces them: the cards, the bars and the
tables are the record, and without script, without WebGL 2 or with the scenes hidden
the page is exactly what the server drew.

How they are built. One first-party ES module, `app/static/js/scenes.js`, and one
stylesheet, `app/static/css/scenes.css`, linked by `base.html` with the asset version
on every page; the module looks for `[data-scene]` stages, and a page without one
imports nothing. With a stage, it checks for WebGL 2 first, keeps the stages that have
something to draw and puts the others away (a Home without a client, a browser without
WebGL 2: `data-scene-state="unavailable"`), and only then imports the pinned three.js
r186 that the Evidence Explorer already vendors (`app/static/vendor/three`,
`PINNED.json`, `tools/fetch_three.py`; nothing from a CDN). A scene reads its facts
from the data attributes the template renders on the cards or the bars of the page
(`data-client`, `data-score`, `data-band`, `data-insufficient`, `data-evidence`,
`data-needs-work`, `data-size`; `data-code`, `data-weight`, `data-count-<status>`), from the same
view model as the ring or the bar beside them, so the two can never disagree and no
request is made; the address a node opens (`data-href`) is accepted only as a path of
this site, one leading slash and nothing else, or the node opens nothing and the card
or the bar keeps its own link. The stage macro (`_scene.html`, `sc.stage(...)`) draws
the lead line and the hide button, the stage with its note, the turn and reset buttons
and the detail line (`aria-live`). The block is hidden in the HTML; where script runs
the stylesheet gives it its room at once (`@media (scripting: enabled)`, the note
"Preparing the scene" on the charcoal), so the cards and the bars under it never move
once the page is drawn, and without script, or when the module puts a stage away, no
empty box appears. When the browser passes the WebGL 2 check but then refuses a context
as a stage is shown (WebGL switched off or unavailable), the stage opens on a short
note that says so (`data-scene-state="error"`), with no empty canvas, and the button
can try again.

The client street (Home, `#rookery-scene`). One office per client along a street. The
offices, road tiles, street lamps and trees are models of Kenney's City Kits
(www.kenney.nl, CC0 1.0; credit given though not required): City Kit Commercial 2.1,
City Kit Roads 2.2 and City Kit Suburban 2.0, twelve unmodified GLB files in
`app/static/models/kenney/<kit>/` with each kit's `Textures/colormap.png` and
`License.txt` (rows with their SHA-256 in `LICENSES-CONTENT.md`, listed in `CITY_FILES`
of `app/ui/brand.py` so a changed model has a new address). `app/static/js/office.js`,
shared with the Evidence Explorer, reads them with a small GLB reader of its own (no
loader addon): one node holding one mesh, positions, normals, texture coordinates and
indices, one material whose colour is the colormap; it refuses any other file
(`tests/test_scenes.py` checks every model uses only that). Each file is fetched once
per page, only when a street is shown, with the version of the scripts, and only the
models the street needs. The score picks the model by band:

| Score | Model |
| --- | --- |
| below 25 | `building-c` |
| 25 to 50 | `building-a` or `building-h` (the client id picks one) |
| 50 to 75 | `building-f` |
| 75 to 90 | `building-skyscraper-a` |
| 90 and over | `building-skyscraper-c` or `building-skyscraper-e` |

Each stands three quarters of the kit's size, turned so its entrance faces the street,
the colormap a step darker and cooler (`TINT`) so it sits calmly on the charcoal; its
width is the client's number of people or devices on a log scale (`data-size`: the people of its newest
Entra export, else the devices of its newest device export, `company_sizes` in
`app/ui/home.py`), one scale for its width and depth within 0.6 to 1.3 of the model,
never deeper than its plot. A light strip runs round the top of the model in the band's
status colour (green for strong or good, amber for fair, red for weak or critical). A
client whose evidence is too thin for a score is the same building in scaffolding round
its bounding box (steel poles, a ledger and an amber board at every lift on its street
and right-hand sides), so its red windows still show; each control that needs work is a
small red lit panel on the street face, on a grid inside the facade (up to twelve); a
client with nothing imported is an empty lot fenced in posts. When a model cannot be
loaded, its offices are the office modelled in code instead (`officeBuilding`: a lobby
of dark glass, 2 to 12 floors for the score, a window facade drawn into a small canvas,
a parapet, a plant room and the light strip), and a street piece without its model is
built in code too, so a scene is never broken. The street has a road of Kenney road
tiles with a crossroad at each end of the block, a pavement, a lawn behind the offices,
Kenney trees and square street lamps between them, and a sun that casts soft shadows.
Disposing a scene frees every geometry, material and texture, the shared model
geometries and colormaps included (their copies on the graphics card; the next mount
uploads them again from the copy read once). Pointing at
an office, or at its card, names it in the hover line; a press chooses it, marks its
card with the violet rail and writes its facts in the detail line; Enter opens the
client. While every client is an empty lot the detail line says so and what to
do (import its exports); with no client at all the stage is put away and Home keeps its
own empty state.

The company card. Choosing an office (a press, or Left and Right on the canvas) opens a
card beside it in the stage: the top of the office is projected to the stage with the
camera and the card stands to its right, or to its left when there is no room, kept
inside the stage; below 600px of stage width it stands under the stage, full width.
On the client ring of the Evidence Explorer the chosen client's name stands over
that office, so the card keeps 2 px clear of the name as it is drawn (`clearOfName`
of `scene-card.js`, the card measured as drawn, rounded up): beside the name when the
card fits there, else under or over it on the side with more room, no taller than
that room (its content scrolls), which is never less than half the stage less 20 px.
That card also stands under a stage lower than 480 px (`docksUnder`; a tablet's
16 by 9 stage is about 360 px high), where the room over or under a name would be
too small to read it.
The server draws one `<template id="client-card-{id}">` per client with the macro of
`_company_card.html` (Home and the client ring of the Evidence Explorer share it), and
`app/static/js/scene-card.js`, imported by both scripts with their own version like
`office.js`, clones it, so no markup is built from strings: the name
(a link to the client), the score and band with the status and score styles of the
driver cards (`at least` and "Insufficient evidence" when the evidence is too thin),
**Needs work** (the client's three most urgent controls in the order of the Needs
work list, each a link that opens the control drawer), **Exports to refresh: N** (its expired and stale
sources, counted as the stat card counts them for all clients; a
link to its evidence page; then ", not imported yet: M" when M sources were never
imported) and Open client, Checklist and Evidence. It is a non-modal
popover, `role="dialog" aria-modal="false"` labelled by its heading, on the keep
surface (the card carries `.rv-keep`) so it reads in both themes. Chosen from the
keyboard, the focus moves to its heading, where Left, Right and Enter still answer;
Escape closes it and gives the canvas the focus back, as its Close button does; a press
outside it (but not in the control drawer it opened), Reset view and Hide the 3D view
close it; the aria-live detail line keeps naming the choice. Home keeps the street.

The client ring (Evidence Explorer, the page without a client). Every active client
is an office on an inner ring, the same Kenney model as on the street (the blocks of a
client's evidence wall stay built in code), and every control of the library
a tile on an outer ring by domain in the worst status any client has for it, in the
tile shapes of the evidence wall, the domains a tile apart on ground bands of two quiet
alternating tints (not status colours). A thin tube joins every client to every control
in the status colour of that pair (none for not applicable), routed through a point
above its control's domain so a domain's links travel as one bundle; the tubes of a
status are one merged mesh. Links are faint (0.22) until a node is chosen; choosing one
glides the camera (0.6 s, immediate under reduced motion) to frame it with the nodes its
shown links reach, fades the rest and shows only its links, and Escape or Reset view
returns to the whole ring. Small dots flow from client to control along the shown not
protected links, never under reduced motion. Each client's name and score stand over its
roof and each domain's name on its sector, in an `aria-hidden` overlay of plain elements
(`.rv-explorer-labels`, `--rv-fs-xs`) placed from the camera, hidden behind it or when
crowded: no name is drawn where it would come within 2 px of another, at any angle of
the turning ring (the chosen name first, then the domains, then the clients nearest
first; `layoutLabels`). Words over a scene are allowed only like this, repeating what
the tables say.
The materials reflect an environment map built in code (`PMREMGenerator.fromScene` of a
few bright panels), not protected tiles glow with an additive canvas-gradient sprite,
and fog and a CSS vignette soften the rim. Four `aria-pressed` filter
buttons in the tool row (a group labelled "Links shown", each with its words and its
number of links) hide or show a status; not protected and needs attention start
pressed. The facts are read from the page, as on Home: the rows of the Clients and
Controls across the clients tables (`data-node` and the attributes of the street) and the client lists of
the `<template id="control-card-{control_id}">` cards. A client opens its company card
(the same macro), a tile its control card: every client with its status, worst first,
each a `data-drawer` link to that control of that client, so the page carries
`_drawer.html`. A press on a filter or a turn button leaves the card open, so a filter
changes what a chosen client shows; Reset view closes it. Left and Right step through the clients and then the controls,
Enter opens the client or the first control link, Escape closes the card.

The domain keep (client overview, `#keep-scene`, in the Coverage by domain card). One
block per domain of the control library, as wide as its weight in the score, built of
its controls in layers from the foot up: protected, needs attention, not protected,
and not checked as glass with an outline, in the status colours of the bars. No scene
draws a wireframe: three.js draws every triangle edge of one, which read as crossed
diagonals. A heavy domain with red
layers stands out at once, which the flat bars tell only one at a time. A press
chooses a block and marks its bar with a line in the margin of the card (the row
itself does not move); Enter opens the checklist narrowed to that domain, the address
its row carries in `data-href`. More than six domains stand in two rows, more than eight
offices likewise, so a row never runs so wide that every node is small.

How a scene answers. The home view fits every node to the stage: `framingDistance`
in `scenes.js` takes the eight corners of every node (its plinth, its layers, its
glass top; `Box3` of the node) and finds the nearest distance at which each corner is
inside the view, in its width and in its height, with six percent of air at each
edge, measured again when the stage changes shape (a folded rail, a turned phone)
unless a person has moved closer or away. The depth of a second row counts, so a keep
of two rows stays whole in its stage.
The stage is 21 by 9 for the client street, 16 by 9 for the keep from 600 px (its two rows
seen from above need the height, or the fit steps back until the blocks are a
quarter smaller) and 16 by 10 on a phone. A drag turns and tilts the scene; the buttons under it turn
it by a step or reset the view; with the canvas focused (an application, a scene) Left
and Right choose the next node and lean the scene a little towards it (never so far
that the row lines up behind it), the brackets turn it, plus and minus move closer and
away, Home resets, Enter opens the chosen node and Escape clears it. Nothing turns by
itself on Home or the client overview (the Evidence Explorer turns by itself
from the start unless reduced motion is asked for, and **Turn by itself** stops or
starts it); under
`prefers-reduced-motion` every move is immediate, also when the setting changes
while the page is open. Frames are drawn only when something changed, never while
the page is hidden or the stage is out of view; leaving the page disposes every
geometry, material and the renderer, and `revrookScene` on each stage offers
`dispose()`, `mount()` and `info()` so a test can cycle a scene and read the
renderer's counts. The scenes start hidden: a page opens on its cards and bars with the stage closed
(`is-closed`, `data-scene-state="disposed"`), its lead line saying what the 3D view
would show, and the button above it reading **Show the 3D view**; three.js is loaded
only once a person presses it, and the choice is kept in this browser
(`localStorage`, `rv-scenes`, `on`) for every page with a scene, the Evidence
Explorer included. The button then offers **Hide the 3D view**: it names the action it
offers next, so it carries no pressed state as well; the detail and the tools go with
the scene, the cards and the bars stay. A lost graphics context stops the drawing with a note and resumes when
the browser restores it, with the ground read again from the stylesheet (a restored
context starts with a black clear colour); a library that cannot be loaded leaves a
note on the stage.
The ground is dark in both themes (`--rv-scene-ground`: the keep colour inside the keep panel, the brand charcoal elsewhere);
the colours on it are the dark-theme status values of `revrook.css`, which reach 4.5
to 1 on that ground. `tests/test_scenes.py` pins the module, the stylesheet, the
macro, the attributes and the routes.

## Clients

The clients list (`app/ui/templates/clients.html`, the pure functions of
`app/ui/clientlist.py`) is where the owner picks the client to work on next, and the
client overview (`client_overview.html`, `app/ui/overview.py`) is where they see
where that client stands before opening the checklist or a report. Both read the same
views, labels and snapshots as Home and the reports; nothing is stored and no rule of
evidence changes.

The list. One table (`table.rv-clients`) with the client name as the row heading, the
last stored report as a small posture ring beside its band and date, the controls of
that report by status as pills with their counts ("3 not protected", "7 need
attention", "1 not checked", or "All checked controls protected"), the date of the
newest evidence with its age and the number of exports, and the row actions. The
widths are set for Inter: from 1440 px a heading and the age of the newest evidence
keep to one line and the name has at least 15rem, so a row is as tall as its pills
and no taller; from 1024 px to 1099 px, just above the cards, the cells give up half
of their side padding, so the six columns fit and the page does not scroll sideways.
The
posture is read from the newest stored snapshot of each client with the same scoring
the report was made with (`last_report_of`), never from a check run on the list, so
the page stays one query for the clients and one for their newest snapshots. A client
without a report says so in words; a client without evidence shows the "No evidence
yet" pill.

Above the table a toolbar carries the search (by name, case-insensitive), the filter
chips with their counts (all, needs work, no report yet, no evidence yet), and the
density (comfortable or compact, `table.rv-table-compact`), and the band chips
(`#bands`, `band_counts` in `app/ui/charts.py`): one chip per band of the scoring
model that holds a client, with its count, for the clients the search and the filter
leave, each a link that narrows the list to that band (`?band=strong` ...
`?band=none` for the clients without a report; the chosen one carries `aria-current`
and its chip under "Filtered by" takes it away). The column headings of
the name, the last report and the newest evidence are sort links with `aria-sort`;
the first click on the score sorts the lowest first and on the evidence the newest
first, and a client without the value a column sorts by comes last whichever the
order. Fifty rows make a page (`.rv-pager`). Every one of these is a query parameter
of `GET /clients` (`q`, `show`, `sort`, `order`, `density`, `page`, `band`), read by
`read_query`, which refuses a value it does not know with a 422 like the checklist
filter does; a page number past the end gives the last page.

The table has no scroll box, so its heading stays sticky while the page scrolls.
Below 1024 px, where the sidebar ends, every row becomes a card (two to a row from
768 px, one on a phone): the heading row is kept for assistive technology only and
each cell names its column before its value. The empty list is
an empty state that says what a client is; a search or filter that matches nothing
is its own empty state with the way back to the whole list.

Bulk actions (`app/static/js/bulk-actions.js` and
`app/static/css/bulk-actions.css`, linked by `clients.html` with their own digest).
The list works without them: the select column, the box that selects the page and
the bar are `hidden` until the script reveals them. With it every row has a select
box labelled with the client name (in the top corner of the card below 1024 px),
"Select every client on this page" above the table is checked, mixed or clear, and a
chosen row is tinted as well as ticked. Once a client is chosen, a bar appears in
the dock that sticks to the foot of the window (`.rv-bulk-dock`, `#bulk-bar`): the
count in words, then Make reports, Download as CSV, Delete and Clear the selection.
The bar sets its own `display`, so it also hides itself (`.rv-bulk-bar[hidden]`)
rather than relying on the base sheet. Every action is one the application already
has, run one client after another with the CSRF token of the page, so a refusal of
one never stops the others: Make reports posts the report builder's own form
(`POST /clients/<id>/reports/snapshot`, the last full quarter) after a dialog that
names the clients; Delete posts the System page's form
(`POST /system/clients/<id>/delete`) after a dialog that asks for the name of every
client, as the System page does, at most ten at a time, and the server checks each
name again; a deletion counts only when the answer is the System page's
`?deleted=1`, never the sign-in page of an ended session. The download is made in the
browser from the rows on the page (a cell that starts like a formula is written as
text). The result (`#bulk-result`, a polite live region) is a card in the dock above
the bar, so what an action did is in view beside the buttons that did it, also after
a deletion has emptied the selection and hidden the bar; a long result scrolls inside
the card (at most 40% of the window) and stays until Dismiss or the next action. It
lists each client with what happened and, for a report, the link to it; after a
deletion it says that the counts drawn above still include the deleted clients and
links to the list again. The dialog (`dialog.rv-dialog.rv-bulk-dialog`) is the native
modal, drawn as a card of at most 32rem in the middle of the window over the veil:
`bulk-actions.css` takes away the base sheet's minimum width and height (the whole
window) and shows it as a block only while open. The focus starts in its first
field, Escape and Cancel close it and the focus returns to the button that opened
it. Cancel is a plain button and the confirm button the only submit button, so Enter
in a name field confirms, and only once every name matches (until then the confirm
button is disabled and Enter does nothing). The list of names scrolls inside the
dialog, so it keeps 5px round its fields (and gives it back with a negative margin):
a list that scrolls clips what is drawn outside it, and the focus ring of a field
(3px, offset 2px) needs that room on every side. The form that adds a
client is a card at the end of the page, and the primary action of the page header
leads to it.

The overview. The client header (`_client_nav.html`) gives the name, the actions
of the page (review the flagged controls, prepare a report for the period) and the
tabs; the breadcrumb of the top bar is the way back to the list. Under it the period toolbar (`form.rv-period`), then:

- Where the client stands (`#posture`): a large posture ring (`.rv-ring-large`, 144 px) with the band, four facts (evidence coverage,
  controls that need work, exports to refresh, the movement since the last report;
  a fifth, not imported yet, between the last two when a source was never imported)
  and the three summary sentences of the report (`#summary`). A client whose
  evidence is too thin shows a dashed ring and the lower bound in words.
- Controls by status (`#status-counts`): one stacked bar (`.rv-mix-bar`) and the
  count beside each status pill, with the way to the checklist; a segment of the bar
  opens the checklist narrowed to that status.
- Needs work (`#needs-attention`): the eight most urgent controls of this
  client in the order of the report (gate controls first, then what is not
  protected, by weight), each with its status, the reasons beyond the status and
  one action; a link to the rest on the flagged checklist; an empty state that says
  what fills it.
- Coverage by domain (`#domains`): one stacked bar per domain of the control library
  with its protected share, its weight and its score, a legend of status pills and
  every number under "Show the numbers" (a column per status: Protected, Needs
  attention, Not protected, Not checked); a segment opens the checklist narrowed to
  that domain and status (the Charts section).
- How fresh is the evidence (`#freshness-card`): the strip that names how many
  sources need a fresh export, with the way to the evidence page (or that every
  source is current); the sources themselves are on the evidence page only.
- Recent changes (`#recent-changes`): the audit entries of this client only, read
  with the same words as Home.

The last row is two columns: the domains, and beside them a side column
(`.rv-overview-side`) with the freshness line and the recent changes as cards, one
under the other and as tall as the domains. The bars of the domains and the bar of Controls by status
grow from their left end when the page opens, the domains 40 ms apart (`rv-bar-in`;
the clip is gone once it has run, so the focus ring of a segment is whole). A fact of
Where the client stands is a phrase and not a column, so it does not use figures of
one width.

## Checklist and control detail

The checklist (`app/ui/templates/checklist.html`) is where the owner scans every
control of one client to find what to fix before a report, and the control page
(`control.html`) is where they read what was checked and write the four lines the
report prints. Both read the same rows, labels and results as the client overview and
the reports; nothing is stored on either page except the notes, saved as they are
typed.

The checklist. Under the client header, the section head names the page and its
purpose, then a canvas band (`form.rv-checklist-toolbar`) holds the tools
of the list: a search over the name, the id, the domain and the owner of a control
(`q`, labelled for assistive technology, the search icon in the field), a Status menu
(any status or one of the five labels, `status`), an Order menu (`sort`: the library
order, the order of the report and the default; status, worst first, with the gate
controls and then the heaviest first among equals; evidence, oldest first, with the
controls that have no dated evidence at the top; name, A to Z), the primary "Show
controls" button and, once a search, a status or another order is in use, a quiet
Reset that takes those three away. It is one GET form in a `search` element labelled
Checklist, so it works without script and the address names what is shown; nothing
submits on its own when a menu changes. Under the tools the two chips with their
counts, all controls and the ones that changed or need a look (the one that applies
carries `aria-current="true"`), keep the search and the order; the chip of a
narrowing from a chart segment takes the domain and the status away and keeps the
rest (`ChecklistQuery.params` in `app/ui/viewmodels.py`). The count line
(`#checklist-count`) says how many controls are shown, the words searched for, the
order in use and when no report exists yet to compare against; the caption of the
table names the order too, in the words of the Order menu, and the sorted column
carries `aria-sort`. A search with no match is an empty state with the search icon
(the check is kept for a clean flagged view) that repeats the words, then the
narrowing and the flagged view in the words of their chips, so a domain or a status
keeps its capitals ("within Not protected"), with a way back to every control; an
unknown order or status is refused with 422. The tools sit in a row that wraps when
the toolbar is too narrow (two rows at 768 and 1024 px, one row at 1440 px, Reset
included), bottom-aligned so the search box lines up with the menus under their
labels; below 600 px each takes the whole width. Narrowing, searching or sorting is a
page change, and every row is its own part of it, named after its control (`view-transition-name` read from `data-control`): a row that stays slides to
its new place, one that leaves fades out and one that comes fades in. The name of the
client with its actions and the tabs are parts too, so they stay where they are from
one page of a client to the next. A browser that cannot read a name from an attribute
cross-fades the table with the page; with reduced motion nothing is animated. The
name of a control is text that takes the link colour when pointed at, as in a
needs-attention list. The table (`table.rv-checklist`) has
no scroll box, so its head stays sticky: the control is the row heading with its
id and "gate control" under it, the status a pill, the coverage and the date in
tabular figures, the owner, and the flags as a short dotted list (`ul.rv-flags`). A
row whose status changed since the last report carries the violet mark of the rail on
its heading cell, and its last column ("What changed or needs a look") opens with "Changed
since the last report: it was ..." and the earlier status. Below 768 px every row is a
card whose facts run as short lines, each cell naming its column but the status chip,
which needs no label; a row with nothing to flag drops that cell. The flagged view with nothing in it is an empty state that says what
would fill it and leads back to the whole list.

The control page. A kicker leads back to the checklist; the title is the control's
sentence, with its id, domain, gate and weight under it (`ul.rv-control-meta`). The
verdict band (`section.rv-verdict`, the signature of the page) shows the status as a
large pill beside the four evidence facts (dated, state, type, coverage), a ledger on
the surface with the ledger shadow. From 1024 px the page splits 3:2: what was checked
(what the check found, the reason where there is one, the sources it reads from by
name, then the rule as the library writes it folded under
`details.rv-rule-more`, then the notes of the check) and the exceptions of this
control (owner, open or overdue as a pill, reason, compensating control, review date;
an empty state leads to the exceptions page) on the left, and the notes card on the
right, which stays in view while the person reads. The notes card holds the suggested
wording on canvas (`.rv-suggestion`), one `div.rv-field` per line with a help text
on "By when", the primary button, a "Saving" indicator (`.rv-notes-saving`, shown
while htmx posts, when the form carries `htmx-request`) and the `aria-live` status
line that receives "Saved at" or the refusal.

The control drawer. The checklist, the home page, the client overview and the
Evidence Explorer carry a closed native dialog (`_drawer.html`, `dialog.rv-drawer`) at
the right edge of the page. A link to a control marked `data-drawer` opens it: the
control of a checklist row, the control and the Open button of a Needs work row, the
gate control and the costliest controls of a score-driver card on Home, the controls
of a company card, and the client links of a control card in the Explorer. Then
`revrook.js` shows the dialog as a modal, so Escape closes it, Tab stays inside and the page
behind is inert, then asks htmx for the control with the drawer as its target
(`HX-Target: control-drawer-body`), which the server answers with
`_control_drawer.html`, the control head and body without the shell. The page and
the drawer share `_control_body.html`, so the verdict band, what was checked, the
exceptions and the autosaved notes are the same in both. The bar of the drawer is a
canvas band with the word Control and the Close button (a `method="dialog"` form);
under it the skeleton shows while the control loads (`aria-busy` on the dialog),
then the head, whose kicker names the client and leads to the control as a page
("Open as a page", for a bookmark or a second tab), the title (which names the
dialog and takes focus) and the body in one column. Closing returns focus to the
link. From 768 px the drawer is 38 rem wide beside the veiled page; on a phone it
is the whole screen. A click with a modifier key, a middle click, a browser without
dialogs, a page without htmx or a request that fails leave the link as it is: the
control page.

## Evidence imports, the profile editor and the integrity check

The evidence page of one client (`app/ui/templates/evidence_imports.html`) is where
the owner sees which export to refresh before a report and what was imported; the
profile editor (`profile_editor.html` and its result part
`_profile_editor_result.html`) is where a technician turns a vendor export into
evidence in five steps; the integrity page (`evidence_integrity.html`,
`app/ui/evidence.py`) proves that nothing in the log changed after it was written.

The evidence page. Under the client header, whose one action is "Import evidence"
(`/imports?client_id=`), the section head names the page and the rule of freshness, then the evidence
verdict (`section.rv-verdict`, the band of the control page): the state of the
client's evidence as one large pill (every export current; `1 stale`; `1 expired, 2
not imported`; no evidence yet) beside five facts (sources, current, to refresh (stale
or expired), not imported yet,
items imported), computed by `evidence_facts` in `app/ui/viewmodels.py` from the
source rows the page shows. Then the parts, each with a section head at h3:
"Refresh these exports", an ordered list (`.rv-refresh`, the oldest export first and
then the sources never imported) whose numbers are the order to work in, with the
state pill, the date of the newest export and what to do ("Not imported yet." and the
first export for a source never imported), or a success strip when
every export is current; the public DNS check; "Sources", a table of every source a
control reads with its state, newest export, the date it goes stale, its age and the
exports kept. The Age column (`age_bars` in `app/ui/charts.py`, matched to its row by
the source code) gives the age in words over one bar per source on one shared scale,
the state token of the export as its fill and the stale date as a mark; the bar is
hidden from assistive technology, since the words say the same, and the legend sits
under the table. "Everything imported" folds its table of every item (its id under
the source, its type, date, state, revisions and size) into a `details` element,
closed, whose summary counts the items, or shows an empty state whose action is
"Import evidence" (`/imports?client_id=`). The head of the page also links the
client's evidence wall in the Evidence Explorer ("Open in Evidence Explorer").
Dates are `.rv-date` (tabular figures, never wrapped); counts are `.rv-numeric`.

The profile editor. The page header names the job; with no client yet the page is
one empty state that leads to the clients page. The form is five steps, each a card
(`fieldset.rv-step` with its legend floated across the card as the title, or
`section.rv-step` with `h2.rv-step-title` for the preview, which has no controls),
numbered with the circle of the Home steps because the steps are a sequence: the
client and the source (each source by its name) side by side and the file in the
import area
(`label.rv-dropzone`, whose hint names the limit and that nothing is stored until
the import); the mapping, one `div.rv-field` per column of the source in the
`.rv-mapping` grid; the preview of the first rows in a scroll region, with the UTC
note as a status strip and an empty state when the file has no data rows; the
profile name with a help text; and the import with the saved profile and the capture
time side by side, or an empty state that says to save a profile first. Every button
has an indicator beside it (`.rv-editor-busy`, named by `hx-indicator`, shown while
htmx posts). Missing required columns and a refused file stay `.rv-errors` with
`role="alert"`; a saved profile is a status strip; an import is a result card
(`.rv-import-result`) with the strip, three facts, the counts, a note on the controls
that read the export (`p.rv-import-reach`: how many they are, and that the other
controls keep their status until their own export is imported), the list of them
(`ul.rv-import-controls`, each a link to its control page when a client is chosen) and
the way to the checklist and the evidence page of the client. Step 3 is always there, with an
empty state while no row can be shown, so the numbers never skip. Before any file is
read the result area is a small empty state that says what to do. Opened from Import
evidence (the link under "Supported exports"), the editor carries the client
(`?client_id=`).

The integrity page. The page header carries the purpose; before a check the page is
one empty state whose action is the check (nothing else is on the page, since the
check is what fills it); after a check the header's action is "Check again". The
result is the verdict band (all chains intact, or how many of how many are broken)
beside four facts (chains checked, records, broken, the time of the check), then the
table of every client's chain (`table.rv-chains`): the result as a pill, the records,
the hash of the latest record in `code.rv-hash` and the problem. A broken chain
carries the not-protected mark on its heading cell beside the words of its pill. An
installation without records is an empty state whose action is "Import evidence"
(`/imports`). The
alert under the table says what the check proves and what it cannot.

Tables that carry `rv-table-cards` (the sources, the items, the chains) become
cards below 768 px like the clients list and the checklist: the heading row stays
for assistive technology, each cell names its column through `data-label`, numbers
align left and an empty cell is dropped.

## Exceptions and reports

The remaining pages: the exceptions register (`exceptions.html`), the report
builder (`reports.html`), the report page (`report.html`), the export history
(`exports.html`), the settings and the glossary (`settings.html`, `glossary.html`,
`app/ui/site.py`), the system page (`system.html`, `app/ui/system.py`) and the
problem page (`problem.html`, rendered by `problem` and `missing_page` in
`app/ui/common.py`). The API, the health and metrics endpoints and the static files
keep their JSON refusals.

The exceptions register. Under the client tabs, the section head names the page
and its rule (an exception never changes a status). Then the verdict band of the
control page: how the register stands as one pill (how many are past their review
date; open with none overdue; no open exception) beside four facts (open, overdue,
closed, the next review date), computed in the template from the rows the page
shows. The table (`table.rv-exceptions`, with `rv-table-cards`) lists the open
exceptions first with the earliest review date at the top: the control with its id
under it, the owner, the reason and the compensating control in a column of their
own, the review date, the state as a pill and the small quiet button that closes an
open one; a closed row is quieter. Without a row the page shows an empty state
whose action leads to the form. The form to add one is a card
(`section.rv-exception-card`): the control, the owner beside the review date (each of
these two with its help text), the reason, the compensating control with its help
text, and the one primary button; a refusal stays `_errors.html` above the fields. Adding or closing one
redirects to the register with `?done=added` or `?done=closed`, which draws a
success strip (`#exceptions-message`) under the section head, because a message in
the page itself would not survive the redirect of the form.

The report builder. Under the section head, a success strip (`#builder-message`)
when the details form was posted without script and came back with `?saved=1`.
Three numbered step cards (`section.rv-step` with `h3.rv-step-title`; a 28 px number
with rounded corners, and a rail joins the steps, because they are a sequence):
the period, two date fields side by side with the quiet button and the period
beside it; the details, the preparer, the plan with its help, and the topics of the
insurer in `fieldset.rv-topics`, one row each (`div.rv-topic`) with the checkbox
beside the owner field, then the "Saving" indicator (`.rv-notes-saving`, shown
while htmx posts the form; the quiet save button is drawn only without script, in
`noscript`, since htmx saves as the person types) and the status line
(`#details-status`, `aria-live="polite"`, "Not edited yet." until the first save) that
receives "Saved at" or the refusal;
and the one primary action of the page, making the report. Beside the steps, in the
side column (`.rv-builder-side`), "Reports made before": a table
(`table.rv-snapshots`) of period, pack date and the way to each report, or an empty
state that says to make the first one. Under both, "Score over time" (`#history`,
`_history_chart.html`), the score of the client at every stored report over 90 days,
a year or all of them, each a mark that opens the report (the Charts section).

The report page. The control head gives the way back to the builder, the title and
the facts of the report (period, pack date, snapshot). Then the export readiness as
the verdict band: "Ready to export" or how many things to fix first, beside the
controls, the open exceptions, the data sources and the preparer. Under it, from
1024 px side by side (`div.rv-report-layout`): the sheet and the side column. The
sheet (`article.rv-sheet` on the charcoal card `div.rv-sheet-band`, `--rv-keep`) is
the signature of the page: a white sheet with the elevation of a dialog, drawn with
the same facts and rules as the cover of the exported file
(`app/reports/report.css`). Its dark cover head holds the logo of the business when
one is set, the running head with the business and the client, the business name at
28 px, the report's own name as the subtitle and the period; then the score dial with
the band beside the cover facts (prepared by, generated, pack date, data sources),
the violet rule, the summary lines (`#summary`), the chart of the controls by status
and the same counts as pills. A business name that is not set shows where it will
be. The side column holds the problems to fix first (`#problems`, `.rv-errors`) or
the success strip, and the card of the two reports (`ul.rv-kinds`), each with its
name, what it is for, the quiet Preview button, the quiet "Download PDF" button when
the installation can make a PDF ([the PDF of a report](reports.md#the-pdf-of-a-report)),
and the primary export button.

A preview opens the file as it is sent, so the file itself fits a phone. Below 40em
on a screen, `app/reports/report.css`
gives the page less padding, the facts one column and the cover title a smaller
size, and a table that is still wider than the page scrolls inside its frame, so the
page never scrolls sideways and no date is broken to fit. Every table of a report is
written by the `table` macro of `_macros.html`: a `div.table-scroll` with
`role="region"`, `tabindex="0"` and `aria-labelledby` its caption (an id unique in
the report), so the keyboard reaches a table that scrolls and a screen reader names
it. The table stays `display: table` (a table drawn as a block loses its rows and
cells in some screen readers), and below 40em its caption is as wide as the frame and
sticks to its left edge, so it wraps and is read whole while the columns scroll. The
frame shows a focus outline. Print (`print.css`) lays the report out on A4: every
printed page carries the disclaimer and the page number at its foot, in the bottom
page margin (the PDF and a print from Chrome or Edge), and the last page has the
disclaimer in full.

A date in a report table is never broken across lines: every cell that holds a date
is `td.date` (`white-space: nowrap`), the column grows instead, and on a phone the
table scrolls in its frame. A "By when" answer is free text, so its cell is `td.date`
only when the answer is one ISO date (the `iso_day` test of `app/reports/render.py`);
longer words still wrap.

The export history. The section head and the success strip after an export, then
the ledger of the kept files (`#exports-ledger`: how many, the newest export, the size
of every kept file and how many people exported them) and the table
(`table.rv-exports`, with `rv-table-cards`): when (UTC), the report, the file, the
size, the SHA-256 and who exported it, then the small download button. The file name
and the SHA-256 are `code.rv-digest`, which breaks anywhere, so a card on a phone
never grows wider than the page; without an export the page is an empty state that
leads to the builder. Below 1024 px the rows are cards one to a row
(`revrook-layout.css`), so a 64-character digest keeps one line.

Settings. The page header with the purpose, the success strip and the errors, then
the form card: the business name and the reminder address, each with a help text
that says what it does and whether a mail relay is set, and the one primary button;
under them, set off by a rule, the logo form of its own (`#logo-form`: the file, with
its help text, and "Upload logo", then "Remove logo" when a logo is set).
Under the section head "Fixed by the rules and the installation", the read-only
facts as cards two to a row from 1024 px (`div.rv-readonly`): the disclaimer as a
lead (`p.rv-quote`), the retention and limits as facts, the weights of the domains
as a table with the ruleset in its subtitle, and the users as chips
(`ul.rv-users`, the first letter as the mark) with the mapping policy under them.

System. The page header with the version and the role, the success strip after a
deletion, then the worker as the verdict band (`#worker-status`, the label of
`app/system.py` as the pill) beside the newest heartbeat, when the banner appears,
the number of schedules and the role of this process. The schedules are a table
(`table.rv-schedules`, with `rv-table-cards`): each schedule by its plain name, its
kind and when it runs in words, the enabled state as a pill and the runs as dates, or
an empty state that says the worker adds them when it starts; from 768 px to 1099 px
the rows are cards two to a row. Two cards side by side from 1024 px: the reminders and outside services as
a list (`ul.rv-services`) of a pill (set, not set, on, off) and its sentence, and
the data export with its primary button and the way to the integrity check. The
deletion of a client is a card with the not-protected rail (`.rv-danger-card`):
one `details.rv-confirm` per client whose summary is the quiet button and whose
body holds the field to type the name and the danger button; opened, the summary
is the pressed button, white on charcoal, so it reads as pressed on a touch screen
too.

Glossary. The page header, then one card (`dl.rv-glossary`): from 768 px each term
sits beside its meaning, on a phone above it. The closing sentence is an alert that
says what a report is.

The problem page. A refusal a person can read stands on the page itself, with no
card (`section.rv-problem`, `role="alert"`): the status code as a 40 px figure in the
link colour (`p.rv-problem-code`, with "Status" for assistive technology), the title
as the `h1`, the message, the details where there are any, one line that says what to
do, and two ways back, Home as the primary button and the clients list as the quiet
one. A route that refuses (404, 409, 413 for an evidence file over the size limit, 422)
or whose evidence store fails (500, "The evidence store failed. Nothing was changed.")
draws it through `problem`; a form sent with
a missing or old CSRF token (403), an address no page answers (404), a method a page
does not take (405), a body over the size limit (413) and an address or value of the
wrong form (422) get the same page through `missing_page`, in the signed-out shell
when nobody is signed in. Under `/api/`, `/healthz`, `/readyz`, `/metrics` and
`/static/` the answer stays JSON. A request from htmx gets a short message to swap in
instead of the page.

## The keep

The layer stylesheet, `app/static/css/revamp.css`, is linked last among the
stylesheets of the shell and versioned like them; the stylesheets a page links itself
(`drivers.css`, `filter-chips.css`, `bulk-actions.css`, `evidence-explorer.css`) come
after it. It changes tokens and adds rules; it never edits `revrook.css`, and it
writes a colour only as the value of a custom property (`tests/test_revamp.py` checks
this and the contrast of every pair it adds).

- **The rail.** The rail rules of `revrook.css` draw with the rail tokens; the layer gives
  them the rail's own values on `.rv-app .rv-header` (`--rv-rail-ground`, `--rv-rail-ink`,
  `--rv-rail-quiet`, `--rv-rail-strong`, `--rv-rail-hover`, `--rv-rail-current`), so the
  same rules draw a light stone rail with a white pill for the page in use in the light
  theme, and a near-black rail in the dark one. The wordmark keeps rev in the ink and
  rook in the link colour.
- **The page title.** The page title stands on the page itself with no band behind it,
  and the client tabs sit under it on a hairline. `--rv-keep` (the brand charcoal;
  near-black in the dark theme) grounds the keep panel of Home and the scene cards
  (`.rv-keep`), where the roles take their dark values, and the card round the sheet
  of Preview and export (`.rv-sheet-band`).
- **Home.** The stat cards are one ledger (columns with hairlines, 40 px tabular figures)
  standing under the page header. Under What moves the score, the keep panel holds the
  gauge (the mean score of every client with evidence; the ring is hidden from assistive
  technology and its number and words are text beside it; a mean that counts a lower
  bound is drawn in the quiet colour) and the stage of the client street. From 1280 px the dashboard
  is two rows of two columns, 7 to 5: Needs work beside Score over time, Controls by
  domain beside Recent changes; below that width each part takes the full width.
- **Scenes.** A stage reads its ground from `--rv-scene-ground` (the keep inside the keep
  panel, the brand charcoal elsewhere); a cool rim light from behind and a fog on the far
  side of the scene give the offices depth.
- **Chips and tables.** A status badge is a soft fill of its status (`--rv-tint-*`) with
  the words in the status colour; a table head sits on the canvas and a row lights on
  hover where the pointer can hover.
- **The checklist, a control and long lists.** In library order the checklist is one
  row group per domain, headed by a row with the domain and its count. A control page
  names the sources it reads; the rule as the library writes it, with its field names
  and source letters, is folded under it. Below 768 px a card puts its short cells two
  to a line, and the imported items and the explorer controls show their first twelve
  rows with a link that makes the table the target and shows every row (no script).
- **The edges of the page.** Beyond 1448 px the content and the top bar stand in the
  middle of the page column; the column clips what lies past them. A folded rule shows a triangle drawn with borders,
  turned down when it is open (Pico's marker is an image the content security policy
  blocks). On a phone the facts of a checklist control run as short lines, the label
  beside its value and the status chip without one.

### The routes

The pages after the client overview have their own layout on the same layer:

- **Exceptions.** The register opens with its verdict as a ledger and the review
  horizon: the coming year as one line, today at its left end, every open exception a
  merlon at its review date and those past their date stacked before today
  (`app/ui/horizon.py`). Merlons closer than a merlon and its gap stack, three at most;
  an exception due more than a year away is counted, not drawn. The words above the
  drawing and the register under it carry the same dates, so the drawing is for the eye
  only. From 1280 px the words stand at the left and the drawing fills the card; on a
  phone every second month is named, in larger letters, and a January without its
  year. A month in the last 28 units of the drawing is named up to its right edge
  (a January there without its year), so no name crosses the card. Each review date
  says how many days are left or late.
- **Reports.** The builder is three steps joined by a rail. From 1280 px the reports
  made before stand beside the steps, 7 to 4, each kept report a row of two lines so its
  period stays whole, and the score over time runs across the foot; the side column does
  not stick, so a long list scrolls with the page. The preview is paper in both themes, a white sheet on a charcoal
  card; inside it the roles, and the Pico colours that read them,
  take their light values.
- **Export history.** A ledger of the kept files; under each SHA-256 its first eight
  characters stand as the seal of the row, to compare by eye with the copy a client
  holds.
- **Settings.** The cover line of every report stands beside the form, a strip of paper
  in both themes, and each domain weight is a bar beside its number.
- **System.** The worker is a verdict ledger, the services are tiles and the clients that
  can be deleted are a grid of quiet buttons, each with its own confirmation.
- **Glossary.** Four chapters and an index of every term; each term has its own address
  (`#term-...`) and is marked when it is the target. The index is a nav, which Pico lays
  out as one row, so the layer sets it back to a column.
- **Verdicts and cards.** A long value in a verdict keeps its words whole, and on a phone
  the action of a card takes the whole card.
- **The keep panel without a scene.** When the browser draws no scene (no WebGL 2,
  nothing to draw, or no script) the panel is one column and the gauge lies on its side.

`tests/test_revamp_routes.py` draws these pages through the application and reads the
rules they depend on; `tests/test_revamp_markup.py` checks that the pages still render
the elements those rules select, where the selectors expect them.

## Floors every page keeps

- Works at 390, 768 and 1440 px without horizontal overflow.
- A focus ring on every control (charcoal in the light theme; white in the dark
  theme, on the sign-in panel and on a keep surface): 3 px, and 2 px on the theme
  switch, the account menu button, a bar segment of a chart and the title of the card
  over a scene. A label on every field,
  one `h1` and one `main`, and no element inside a `<p>` that a browser would close
  early (`tests/html_structure.py`, see [docs/testing.md](testing.md)).
- Empty, loading, error and success states designed; copy in plain words, active
  voice, sentence case.
- No external font, image, script or style; no tracking.
