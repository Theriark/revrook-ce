# Screenshots of the web interface

The pictures the [guides](../guides/README.md) and the [README](../../README.md) use.
Every one is a live capture of the Development site of revrook CE, with the synthetic
example data of that installation only. The two sign-in pictures were taken signed
out; every other picture was taken signed in as the first-run administrator of that
installation, named `revrook-admin` in the pictures, the name the site showed for that
account then (it now shows the account's username in that place).
No picture is a mock-up or was edited, and none holds a credential, a real person or a
real customer.

## The current set

The 62 pictures come from these sessions, each recorded in `MANIFEST.json`:

| Date | Commit | Pictures |
| --- | --- | --- |
| 2026-12-17, 12:44 to 12:45 UTC | `b1c4afc6ac0393cfde766c0d9f0875494c443e4d` (merge of pull request #181) | 4: `control-drawer-1440.png`, `imports-390.png`, `clients-390-selected.png` and `home-1440-rook-chosen-dark.png` |
| 2026-12-15, 22:31 UTC | `00ae7f3dd78894707c594591dff7fd45d8fff36d` (merge of pull request #179) | 2: `checklist-1440.png` and `checklist-390.png` |
| 2026-12-15, 19:22 to 19:44 UTC | `7ff2a8ecedcf9f9d16f66a213068fddfb1a39adb` (merge of pull request #178) | 44: every other picture that names a client of the development seed or the business |
| 2026-12-11, 17:16 to 17:26 UTC | `9bfbb246a63f4ad5595cc8ca03ed7cc87d02a326` (merge of pull request #172) | 7: the glossary, the problem page, `evidence-1440-dns-check.png`, the top of Home on a phone and three of the keep pictures |
| 2026-12-07, 19:13 UTC | `15d10a933a4bcb75e0d6597c63bc12b0fe0fbdec` (merge of pull request #161) | 1: `evidence-1440-dns-check-done.png` |
| 2026-12-07, 16:37 to 16:41 UTC | `ec65799cc7a5927e8352eef0d864f15d76c7a51e` | 2: `client-overview-390-keep.png` and `client-overview-390-keep-dark.png` |
| 2026-11-13, 22:44 UTC | `0f705cace6f1d91c950693a2f1d67552904a2744` (merge of pull request #135) | 2: `sign-in-1440.png` and `sign-in-390.png` |

### The pictures of 2026-12-17

On 2026-12-17, between 12:44 and 12:45 UTC, four pictures were taken again in one
browser session on the Development deployment of `b1c4afc` (the merge of pull request
#181), whose System page showed `revrook 27.0.0, build b1c4afc6ac03, role all`:

- `control-drawer-1440.png`: the checklist behind the drawer showed the earlier search
  placeholder; it now reads **Name, id, domain or owner**, as in `checklist-1440.png`.
- `imports-390.png` and `clients-390-selected.png`: both were taken before the clients
  of the development seed were renamed. The Client list of Import evidence and the
  clients list now open on **Ashby Dental Ltd (synthetic)**, and the three clients
  chosen are Holm Builders Ltd, Kestrel Print Ltd and Mill Bakery Ltd.
- `home-1440-rook-chosen-dark.png`: the card chosen before, of a client with no control
  to fix, did not scroll. **Right** was pressed twice to choose **Example with gaps
  (synthetic)**, whose card shows its name, score and the first controls of **Needs
  work** and scrolls inside the stage for the rest, as guide 8 explains.

The three clients were chosen and the selection cleared with **Clear the selection**,
and the control drawer of PC-ACC-01 was opened; nothing was made, typed or deleted.

### The pictures of 2026-12-15

On 2026-12-15, between 19:22 and 19:44 UTC, 47 pictures were captured again in one
browser session on the Development deployment of `7ff2a8e` (the merge of pull request
#178), whose System page showed `revrook 27.0.0, build 7ff2a8ecedcf, role all`. That
merge renamed the four clients of the development seed (Ashby Dental Ltd, Kestrel Print
Ltd, Holm Builders Ltd and Mill Bakery Ltd, each followed by "(synthetic)", each
keeping its history under the new name), set the business name of the installation to
"Brightwater IT Services" and changed the words Settings used for the accounts of
the seed. Every picture whose frame named one of them was taken again, so the set
names every client as the site does.

`checklist-390.png` was not: its frame showed the checklist search placeholder, which
was cut at the phone width and which the same pull request shortened. At 22:31 UTC the
same day, once the merge of pull request #179 (`00ae7f3`, whose System page showed
`revrook 27.0.0, build 00ae7f3dd788, role all`) had reached the site, it and
`checklist-1440.png` were taken again: the placeholder reads **Name, id, domain or
owner** and fits its field at 390 px. The two pages were only read.

The other 14 pictures were not taken again because they named no client of the
development seed and no business in their frame that day: the two sign-in pictures,
the problem page, the glossary, the top of Home on a phone, the top of Import evidence
on a phone and the selection row of the clients list, the five keep pictures and the
two DNS card pictures. The two of Import evidence and the clients list were taken again
on 2026-12-17 (see above) and now name clients of the development seed.

For the import pictures the three recognised files (a leavers list, a Conditional
Access export and an Intune export, each a new revision of a source already imported)
and a help-desk CSV that matches no source were imported once more for Ashby Dental:
the first two attempts of the session were refused as duplicates or future-dated, and
the last one is the result pictured (3 of 4 files imported). The evidence chains were
checked, the profile editor mapped a synthetic leavers file without saving it, three
clients were chosen with the two dialogs closed on Cancel, the control drawer of
PC-ACC-01 was opened, and the rail was folded and unfolded with its button. Over the
client ring the closest two names stood 2.81 px apart at 1440 px and 3.81 px at
768 px, measured in the page.

### The pictures of 2026-12-11

On 2026-12-11, between 17:16 and 17:27 UTC, 53 pictures were captured again in one
browser session on the Development deployment of `9bfbb24` (the merge of pull request
#172), whose System page showed `revrook 27.0.0, build 9bfbb246a63f, role all`. That
pull request changed the words of most pages: **Needs work** and its order (gate
controls first, then Not protected before Needs attention, then by weight), **Review
what changed**, the client ring of the Evidence Explorer, the schedules of System named
in words, the cover heading of Settings, the plain source names of the profile editor,
**Open in Evidence Explorer** and the glossary; and the final disclaimer is printed at
the foot of every page of a report. Two Development clients had been given neutral
synthetic names the same day: **Well protected example (synthetic)** and **Example with
gaps (synthetic)**. Every picture that showed one of these was taken again, so that the
set shows one build.

At about 17:48 UTC six more Development clients were given neutral business-style
names: Harbourside Dental, Fernhill Joinery, Kestrel Accounting, Meadowbank Lettings,
Riverside Architects and Larchwood Veterinary, each followed by "(synthetic)". Only the
names changed. The 23 pictures that showed them were taken again between 17:49 and
17:55 UTC on the same build.

At 19:45 UTC eight pictures were taken again on the Development deployment of
`9744992` (the merge of pull request #174, build `97449926f3f3`): the checklist view
and the overview action now share one name (**What changed or needs a look** and
**Review what changed or needs a look**), and the help of **Plan for next quarter**
names **Remediation roadmap and next quarter**. Only the control drawer was opened and
the rail folded and unfolded for them.

The two sign-in pictures were not taken again: they differ from the page on
`9bfbb24` only in the pressed theme button that the capture browser's cookie sets.

Over the client ring the closest two names stood at least 2.81 px apart at 1440 px and
at 768 px, measured in the page just before and just after each capture. Changes made for the session: the
evidence chains were checked; the profile editor read `leavers-synthetic.csv` and mapped
its columns without saving a profile or importing it; three clients were chosen and the
Make reports and Delete dialogs closed with Cancel; the control drawer was opened;
`example.com` was typed on the DNS card and the check was not run; the 3D view was
hidden once and shown again and the rail folded and unfolded with their own buttons.
The dark pictures were taken with the browser's colour scheme set to dark; the theme
stored with the account was not changed.

### The pictures of 2026-12-07

On 2026-12-07 every picture of guides 2, 4, 8, 9 and 11 was captured again in one
browser session, so that each of those guides shows one data set: the twelve clients
of the installation as they were that day. Before the session an example client was
deleted, so the installation holds the twelve clients of every other picture (the four
clients of the development seed and eight example clients). The session also brought the earlier pictures up
to date: the client ring is taken at an angle where no two names overlap, the
evidence wall shows **Turn by itself** (motion was not reduced), the DNS card is taken
with only the mail domain typed, and the company card of Home is pictured as the stage
draws it (its top, with the rest reached by scrolling the card). `system-1440.png` was captured in the same
session, because its list of clients to delete named the example client deleted before it,
and taken again at 22:33 (see below).

The evidence of the twelve clients was imported on 2026-11-13, so on 2026-12-07 most
exports are expired and every client has too little evidence for a score: the scenes
show offices in scaffolding and the gauge a lower bound (23.7). The pictures show that
state as it was. Changes made for the session: the example client above was deleted; three
clients were chosen and the Make reports and Delete dialogs closed with Cancel; the
control drawer was opened; the 3D view was hidden once and shown again and the rail
folded and unfolded with their own buttons; and, last, the public DNS check of Kestrel
Print Ltd (synthetic) was run once for `example.com` with the weekly box unticked.

At 19:13 UTC the same day `evidence-1440-dns-check-done.png` was taken again on the
Development deployment of `15d10a9` (the merge of pull request #161): since then the
card shows the client's saved weekly check without the two Microsoft 365 selectors,
so the card of Kestrel Print Ltd (synthetic), whose weekly check is saved for
`example.com` with no extra selector, shows that domain and an empty **Extra DKIM
selectors**. For it the public DNS check of Kestrel Print was run twice more for
`example.com`, with the weekly box unticked; the weekly check stays switched off.

At 22:33 UTC the same day three pictures were taken again on the Development
deployment of `55c214d` (the merge of pull request #166), with the same twelve clients
and Settings back to its business name with no logo: `evidence-1440.png`, because **Items
imported** now counts the same items as **Everything imported** (58, pull request
#161); `evidence-explorer-768.png`, because no two names over the client ring are
drawn within 2 px any more (pull requests #162 and #164; the frame was taken when the
closest two stood 3.81 px apart, measured in the page); and `system-1440.png`, which
shows `revrook 27.0.0, build 55c214d7161f, role all`. Nothing was changed for them.

### The set of 2026-11-13

On 2026-11-13, between 22:40 and 22:44 UTC, all 62 pictures were captured again,
because pull requests #127 to #135 revamped the interface in place after the set of
`544b166`: Inter, shipped with the installation, as the typeface of every page and of
the exported reports; the 28 px page title; motion (a page change that keeps the rail
and the top bar still, lists and arcs that arrive); the attention list read as text;
the clients table fitted to the wider typeface; on the client overview, **How fresh is
the evidence?** and **Recent changes** in a column beside **Coverage by domain**; and one
page frame, so nothing shifts between two pages. Every picture keeps its file name, its
window, its theme and its rail state. Two of them, the sign-in pictures, are still the
pictures of that day.

This set was taken on a deployment, with the 3D view shown on every page that has a
scene. One picture, `home-1440-scenes-hidden-dark.png`, shows the stage closed on
purpose: guide 8 explains **Show the 3D view** with it. The browser drew the scenes with
a hardware GPU and reached the site over its public address.

| Fact | Value |
| --- | --- |
| Commit | `0f705cace6f1d91c950693a2f1d67552904a2744` (merge of pull request #135) |
| Image | `ghcr.io/theriark/revrook-ce@sha256:22d402c93e9a387817d291d69ba539b8089de91a2c83531fac04ca2d8c33ef94` |
| Evidence | the System page showed `revrook 27.0.0.dev0, build 0f705cace6f1, role all` during the session of 2026-11-13 (`system-1440.png` now shows the build of 2026-12-15, see above) |
| Version shown | `27.0.0.dev0` on the System page, with the build commit beside it |
| Browser | Playwright for Python driving the installed Chrome 157, headless, CSS-pixel scale |
| Account | the first-run administrator, named `revrook-admin` in the pictures, signed in with a session cookie made on the Development server; no password typed |

`MANIFEST.json` in this folder is the capture manifest (schema 4): for every picture its
file name, SHA-256, size in bytes and pixels, the page, the window it was taken in
(width and height), the theme, the state of the rail, a code for the frame, the capture
time in Europe/Lisbon, the file the capture script wrote, what the frame shows and the
pages that use it; for the set, the candidate and how it was read, the privacy checks,
every change made to the Development data for the captures, what was not captured and
why, and the known limits. Every picture keeps the SHA-256 of the one it replaced under
`replaces`; `recapture` lists all 62.

The desktop view is the picture at 1440 px; the pictures at 768 px and 390 px are the
tablet and phone views and say so in the captions of the guides and the README.

What is pictured:

- **The top bar** on every signed-in page of the app shell: the breadcrumb, the search
  (left out on the clients list, which has its own), the theme toggle and the account
  menu (closed: its initial and name). A report preview has no top bar.
- **The import page**: Import evidence as it opens on a client, four synthetic files
  chosen, and the result table with three files imported and one refused as not
  recognised; the page on a phone.
- **The public DNS check**: the card before the run, with the mail domain typed, and
  after it, with the message that the result is stored.
- **The scenes** at 1440, 768 and 390 px, in the light and the dark theme: Home with the
  stage closed behind **Show the 3D view**, then with the street of twelve offices
  drawn, an office chosen from the keyboard with its company card open and the rail
  folded; a client overview with the domain keep, a domain chosen, the rail folded; the
  Evidence Explorer as it opens on the client ring (1440 and 768 px) and the evidence
  wall of one client (`?client_id=21`, 1440 px dark and 390 px).
- **Every other flow**: the score drivers and the score over time on Home; the filters
  in use, the selection with the Make reports and Delete dialogs on the clients list,
  and the selection on a phone; the checklist and its tools at 1440, 768 and 390 px; the
  control drawer and the page of a control; the evidence page of a client; the integrity
  check; the profile editor before and after reading and
  mapping a synthetic leavers file; the exceptions register, the report builder, the
  preview, the rendered review on a screen and on a phone, the export history; the
  settings, the system page with its version, build, worker and schedules, the glossary,
  the problem page and the sign-in page.

How a frame is made. Most pictures are the browser window at a given size: a window
as tall as the page shows the whole page with the rail drawn to its foot; a window
that ends above a section, or that is scrolled to a section, shows exactly that part.
A full-page capture is used only where the rail does not need to reach the foot (the
sign-in page, the narrow layouts, the rendered report). The manifest names the frame
of each picture.

### Six pictures of 2026-11-14

On 2026-11-14 at 04:16 UTC five pictures were captured again, on the Development
deployment of `56e697d499efc101c1013079f32b0594c5fc97e4` (the merge of pull request #139, image
`sha256:a883ae686ad2ccdbc59b2d6455338ea103b1a8fdc4b9e9a5f03dca2a337d7671`): `settings-1440.png` and the four pictures of the rendered review
(`report-preview-file-1440.png`, `report-preview-file-full-1440.png`,
`report-preview-file-390.png`, `report-preview-file-390-table.png`). Pull requests
#137 to #139 gave the reports the look of a document (a cover with a dark head and
the score dial, a status bar, findings that say what was checked and the usual next
step, a section for what could not be checked, a mark for each domain) and Settings
a block for the logo of the business. The review pictured is now the one of Kestrel Print
Ltd (synthetic), report 20, a client with open findings, so that the findings are
seen; the pictures of the report builder, of Preview and export and of the export
history still show Ashby Dental Ltd (synthetic). The other 57 pictures were then those of
2026-11-13, byte for byte. For these five, two reports of Kestrel Print were made on
Development that day (19 and 20), a made-up logo was uploaded on Settings and
removed again the same day (no logo is saved there, as the picture shows), and the theme of the administrator's account was switched to Light and back.

At 16:17 UTC the same day a sixth picture followed, `report-preview-1440.png`, on the
Development deployment of `af35cfa59234ffafd435deaeecc0058fb2ab18de` (the merge of pull request
#141, image `sha256:51ec1759636f6c8d7c3f8c6716a98c497804ce91813fe27e7223c3efdb0d3783`): the page **Preview and export** of report 18 of Ashby Dental Ltd
(synthetic), whose paper sheet is now drawn as the file is. Only the theme of the administrator's
account was switched for it, and put back.

At 19:20 UTC the same picture was taken once more, on the Development deployment of
`fd6e0f95f75868d7e38b3261241a61e59377279c` (the merge of pull request #144, image
`sha256:2c7d242030463a28fb2cdafd4b2d4c96a2e12ec791e544b575a869bda4c45c72`): the card of the reports now offers **Download PDF** beside Preview.

## Kept out of the pictures

**Recent changes** on Home stays out of the pictures: Home is pictured in a window that
ends above it, because on the seeded installation its entries can name a sign-in account
the development seed made before it stopped making accounts, kept as history. Settings is pictured in a window that ends above **Users and mappings**, which
lists the one administrator. **Recent changes** of the client overview is pictured: on Kestrel
Print Ltd (synthetic) its ten entries were all made by the administrator, named
`revrook-admin` in the pictures. Before every capture the text of the frame was read
for an e-mail address and an issue-tracker key: no key was found, and the one address
is `reminders@example.test` in the reminder field of Settings, a reserved test domain.
The **Export history** of Kestrel Print Ltd (synthetic) stays out too: one of its rows
names a seeded sign-in account.

Changes made for the captures of 2026-11-13. **Prepared by** of Ashby Dental Ltd (synthetic) was written
as `revrook-admin` and two reports were made for it; the newer one is the report
pictured. The eleven synthetic exports of the Development seed's gaps and tidy profiles
were written again by the seed's own builders and imported for Kestrel Print Ltd (synthetic)
and Ashby Dental Ltd (synthetic), so that their evidence is current. A first run of the
capture script was discarded (it cut the client overview above the keep); it made the
same changes as the run kept. On the import page, three recognised files written again
with a new capture time were imported for Ashby Dental Ltd (synthetic): a leavers list of
two invented people at `seed.example.invalid`, a Conditional Access export and an Intune
export, each a new revision of a source already imported; the fourth file, a help-desk
CSV that matches no source, was refused and nothing of it was stored. The public DNS
check of Kestrel Print Ltd (synthetic) was run for `example.com`, a reserved documentation
domain, with the weekly box unticked, so its weekly schedule stays off. The evidence
chains were checked; the profile editor read `leavers-synthetic.csv` and mapped its
columns without saving a profile or importing it; three clients were chosen and the two
dialogs were opened and closed with Cancel; the control drawer was opened; the rail and
the 3D view were switched with their own buttons; the theme, stored with the account,
was switched for the dark and the light pictures and put back to dark, as it was.

## Reading the pictures

- The scenes start hidden. `home-1440-scenes-hidden-dark.png` is Home as it opens; every
  other picture of a scene shows it after **Show the 3D view** was pressed, a choice the
  browser keeps for Home, the client overview and the Evidence Explorer together.
- The installation pictured holds twelve clients: the four clients of the development
  seed (Ashby Dental, Kestrel Print, Holm Builders and Mill Bakery) and eight example
  clients whose evidence comes from synthetic export packs. Their evidence has aged, so
  every client has too little evidence for a score and is drawn in scaffolding with a
  lower bound (the gauge read 23.7 when it was pictured on 2026-12-15). Each picture
  shows the state of its day.
- The business name of the installation pictured is "Brightwater IT Services", a
  made-up name, so the report pictures print it and the preview says the report is
  ready to export. Ashby Dental has one open exception and one kept export. Example
  clients are deleted from this installation as checks go on (26 before the pictures of
  2026-11-13, 42 when the integrity page was pictured on 2026-12-15: 54 chains, 420
  records), so the integrity page folds their chains into one line.
- On the phone pictures the navigation wraps onto three rows, and the tabs of a client
  are a strip that scrolls sideways; the chevron at its right edge says more links lie
  beyond ([design system](../design-system.md)).
- The Evidence Explorer turns by itself until a person drags or turns it or frames a
  choice, so each of its pictures shows the scene at the angle of that moment.
- `report-preview-file-full-1440.png` is the whole rendered review, 15,333 px tall,
  with the final disclaimer at the foot of every sheet; it was judged by its structure
  and the text of the page.

## Known limits of this set

- The installation pictured is shared example data: its clients, scores and dates are
  those of the day of each picture (2026-12-15 for most) and change as checks go on.
- The scenes were drawn by a hardware GPU in headless Chrome; no phone or touch screen.
- A still picture does not show motion: each one is the page at rest, after its
  entrance.
- The note a stage shows when the browser refuses a WebGL context is not pictured: the
  capture browser draws the scenes ([guide 8](../guides/08-scenes-rail-and-explorer.md)).
- The run of the Microsoft 365 export script is not pictured: it runs on the MSP's own
  machine against a tenant, and the documentation set has no tenant
  ([guide 10](../guides/10-microsoft-365-export.md)).
- The account menu is not pictured open.

## History

The earlier capture sets are history and are not used as the current preview: the 62
pictures captured on the night of 2026-11-12 on a local build of `544b1660` with the
Evidence Explorer table fix, the 62 pictures captured on the evening of 2026-11-12 on a
local build of `6ee1bba0`, the 26 pictures captured again on the morning of 2026-11-12
on `38da74b7` (Development), the set of 2026-11-11 (taken on `99aaf21b`, Development),
the set of 2026-10-27 (taken on `d0a2e9fe`, `f6fc7085` and `ab870e4d`, schema 4), the
set of 2026-10-25 (taken on `b4634182`, schema 4), the set of 2026-10-24 (taken on
`314d239c`, schema 4) and the sets of 2026-10-21 and 2026-10-22 (taken on `c41125fd`,
`f143e3db` and `6247addf`, schema 3). Each picture keeps the hash of the one it replaced
under `replaces` in the manifest, and that picture is kept byte for byte in git at the
commit the new picture was taken on, which was committed before the new picture
(`git show <commit>:docs/images/<file>`):

| Pictures | The picture they replaced is in git at |
| --- | --- |
| the four of 2026-12-17, 12:44 to 12:45 | `b1c4afc6ac0393cfde766c0d9f0875494c443e4d` |
| the two of 2026-12-15, 22:31 | `00ae7f3dd78894707c594591dff7fd45d8fff36d` |
| the 44 of 2026-12-15, 19:22 to 19:44 | `7ff2a8ecedcf9f9d16f66a213068fddfb1a39adb` |
| the seven of 2026-12-11, 17:16 to 17:26 | `9bfbb246a63f4ad5595cc8ca03ed7cc87d02a326` |
| `evidence-1440-dns-check-done.png` (2026-12-07, 19:13) | `15d10a933a4bcb75e0d6597c63bc12b0fe0fbdec` |
| the two of 2026-12-07, 16:37 to 16:41 | `ec65799cc7a5927e8352eef0d864f15d76c7a51e` |
| the two of 2026-11-13 | `0f705cace6f1d91c950693a2f1d67552904a2744` |
