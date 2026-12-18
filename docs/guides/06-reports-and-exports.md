# 6. Reports and exports

Two reports are made from one stored state of a client: the **quarterly security
review** and the **cyber insurance evidence pack**, each as one HTML file with print
styles ([reports](../reports.md)). **Download PDF** gives the same report as a PDF
file, ready to send (on an installation with the browser the image carries; without
it, the page says to print the preview).

Before the first export, set the name of your business in **Settings**
([1. First start](01-first-start.md)).

## The report builder

Open a client and its tab **Reports** (or **Prepare a report** on the overview).

![The report builder at 1440 px](../images/report-builder-1440.png)

1. **Choose the period.** The quarter the report covers; the last full quarter is
   chosen for you. Change the dates if you like and press **Use this period**. The
   evidence is still read as it is today. A period may not be longer than 401 days,
   counting the first and the last day, or end in the future.
2. **Write the details.** **Prepared by** goes on the cover; **Plan for next quarter**
   is one line per step and becomes the numbered plan under **Remediation roadmap and
   next quarter** in the review; the
   insurance topics and the owner of each go into the pack. Everything here is saved as
   you type (the line under the form says "Not edited yet." until then, and when it was
   saved); without script a **Save the details** button posts it instead. The notes for each control are written on its own page
   ([4. The checklist](04-checklist-and-control-notes.md)); the review prints only
   the notes that were written, never a placeholder for an empty one.
3. **Make the report.** Press **Make the report for this period**. This stores the
   state of the client today as a snapshot and opens the preview page. A second press
   within 30 seconds, for the same period and with the same evidence and results,
   opens the report the first press made instead of storing another.

The three steps are joined by a line down their left side. **Reports made before**
lists up to the 20 newest reports of this client, the newest first, each with its
period and pack date. Its note says **The one report of this client** when there is
one, **All N reports of this client** while every report is listed (up to and
including 20), and **The 20 newest reports of this client** once there are more and
older ones are left out; a client without a report has no note, only the empty list.
**Preview and export** opens each from the snapshot it was made from. From 1280 px it
stands beside the steps. **Score over time**, under them, draws the score of this client
at every report made before (90 days, a year or all reports), up to the 400 newest; the
card then says that older ones are left out. A point opens that report.

## Preview and export

![Preview and export at 1440 px](../images/report-preview-1440.png)

- The band says whether the report is ready to export, with the controls, the open
  exceptions, the data sources and the preparer. Beside the sheet, **N things to fix
  first** lists what stops an export, each line saying what is missing (the usual first
  one is the business name), or the page says **Nothing stops this report from being
  exported.**
- The paper sheet, white in both themes and set in a charcoal frame, shows the cover and the summary as the client receives them:
  the dark head with your logo, your business, the client and the period, the score dial with its band, who prepared it and when,
  the summary sentences and the controls by status as one bar above their counts. The whole file is what **Preview** opens.
- **Download PDF** saves the report as a PDF file: the cover is a sheet of its own, every sheet carries the disclaimer and
  its number at its foot, the last page has the disclaimer in full, and the colours are kept. It is the preview, printed for you ([how](../reports.md#the-pdf-of-a-report)). The PDF is not kept by revrook; the copy that
  is kept, with its hash, is the export.
- **The reports**: for each of the two, **Preview** opens the file as it would be sent,
  and **Export the quarterly security review** or **Export the cyber insurance
  evidence pack** keeps an unchangeable copy and its SHA-256 and opens the export
  history.
- A file is made from the stored snapshot together with what is current when it is
  made: the details of step 2, the notes written for each control, the name of your
  business and the logo in Settings, the open exceptions of the client and the date it
  is generated. A preview or an export made later of the same report therefore shows an
  exception recorded after the snapshot, and the band counts it. The same snapshot
  with the same details, notes, business name, logo, exceptions, date and preparer
  gives the same bytes (when **Prepared by** was never saved, the preparer is whoever
  makes the file) while the earlier report it is compared with is still kept; once the
  retention purge removes that report, the summary says there is no earlier report to
  compare with. The export history keeps each exported file exactly as it was sent for
  `PACK_RETENTION_MONTHS` after the export (25 by default), then deletes it.

## The rendered report

**Preview** of the quarterly security review opens the file itself, as the client
receives it: one HTML file laid out as sheets of paper. The cover opens with a dark
head: your logo when one is set in Settings, the name of your business, the report,
the client and the period. Under it stand the score as a dial with its band, who
prepared it (the **Prepared by** of the report builder), the date it was generated, the
pack date, the data sources and the start of the SHA-256 of the snapshot it was made from, with the rules it was scored with, followed by
the disclaimer that every report prints.

![The cover of the rendered quarterly security review at 1440 px](../images/report-preview-file-1440.png)

After the cover come the summary (score, evidence coverage and band in one row, and
the controls by status as one bar above their table), the coverage by domain, and the
**top findings**. A finding names the control and its status, the evidence it was read
from and its date, **what was checked** (what the check found when the report was
made) and, when you wrote no recommendation for it, the **usual next step** of that
control; what you write under **What we recommend** takes its place. Notes you wrote
for a control outside the top findings follow under **Notes on other controls**; a
control the roadmap carries is listed there only when it has **What we did** or
**What we need from you**. **What could not
be checked** lists the kinds of evidence the unchecked controls wait for, and under
**Read, but the export does not decide these controls** the controls whose export was
read but does not hold what decides them, with the export and the reason (an empty
Conditional Access export, for MFA enforced and legacy sign-in blocked). The roadmap
and the plan for next quarter are printed only when you wrote them.

The whole file, from the cover to the appendix of each domain and the important
notice, is one tall picture in
[report-preview-file-full-1440.png](../images/report-preview-file-full-1440.png); its
sections are described in [reports](../reports.md). The cyber insurance evidence pack
opens the same way from its own **Preview** and is not pictured here.

## A report on a phone

The file fits a narrow screen as well as paper. Below about 640 px it has less padding,
the dial above the facts of the cover, a smaller title, and the page never scrolls
sideways. A table that is still wider than the screen scrolls inside its own frame:
swipe it, or give it focus with Tab and use the arrow keys. Its caption stays whole at
the left edge while the columns move, and a date in a table is never broken across
lines. Printed, or saved as a PDF from the browser, the report keeps the A4 layout:
the cover is a sheet of its own, short sections follow one another, every printed page
carries the disclaimer and its number at its foot (the PDF and a print from Chrome or
Edge), the last page has the disclaimer in full, and the colours print without the
background option.

![The cover of the quarterly security review on a phone at 390 px](../images/report-preview-file-390.png)

![The controls by status table of the review on a phone at 390 px](../images/report-preview-file-390-table.png)

## The export history

Open the tab **Export history** of the client.

![The export history at 1440 px](../images/export-history-1440.png)

The verdict band counts the kept files, the newest export, their total size and how
many people exported them. Each exported file is kept as it was sent for
`PACK_RETENTION_MONTHS` after the export (25 by default,
[configuration](../configuration.md)), with the time (UTC), the report, the file name,
the size, the SHA-256 and who exported it; under each SHA-256 its first eight
characters stand as the seal of the row, to compare by eye with the copy a client
holds. **Download** sends the kept copy, checked against that hash, and never makes it
again; a copy altered on disk is reported instead of sent. Deleting the client deletes
its exports.

Next: [7. Settings, System and the glossary](07-settings-system-and-glossary.md).
