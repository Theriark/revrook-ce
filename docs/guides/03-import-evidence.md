# 3. Import evidence

Evidence is the export of a tool, with the time it was captured. The usual way to
bring it in is the **Import evidence** page: drop every export of a client on it at
once and revrook recognises each file by its columns. Two other ways remain: the
**Profile editor**, for a vendor export whose columns have other names
([the profile editor](#the-profile-editor-for-an-export-with-other-column-names)),
and the API (`POST /api/v1/clients/{id}/evidence`, used by `scripts/demo.sh`). Which
exports exist and what each column means is in [importers](../importers.md).

One source is not a file: the public DNS check runs from the evidence page of a
client ([11. The public DNS check](11-public-dns-check.md)). The six Microsoft 365 files
are files like the others: a script writes them for you ([10. Export Microsoft 365 with
the script](10-microsoft-365-export.md)) and you drop them on this page.

## The import page

Open **Import evidence** in the Evidence group of the rail, or press **Import
evidence** on the evidence page of a client, which opens the page on that client.

![Import evidence at 1440 px](../images/imports-1440.png)

1. **Client and files.** Choose the **Client**. Leave **When the files were exported
   (UTC)** at now, or set it to the time the tool made the exports: it is used for a
   file that gives no time of its own, such as a CSV file without an `exported_at`
   column or a Microsoft Graph file without the top-level `capturedAt` the export
   script writes. A Secure Score file always keeps the time of its newest reading; its
   `capturedAt` is not read. Drop
   the exports on the area, or choose them: CSV or JSON,
   up to 20 files and 20 MB in all. The names of the chosen files appear inside the
   area.
2. **Import the files.** Nobody picks a source: each file is matched to the source
   whose columns (a CSV) or fields (a Graph JSON file) it has. A Graph answer without
   a record, a tenant with no Conditional Access policy for example, is recognised by
   its `@odata.context`. When two sources fit a file, the one that finds the most of
   its columns wins; a tie is not guessed, and the file is refused with the names of
   the sources, to be imported from the profile editor.
3. Read the result, **N of M files imported**. Every recognised file is stored on its own, as an import
   through the API would store it, so a file that is refused (a duplicate, a missing
   column, columns that match no source) stops none of the others. The table names
   each file, its source, what happened to it, the facts stored and the rows refused.
   The file name is shown in this table only and is never stored.

![Four synthetic files chosen on Import evidence at 1440 px: a leavers list, a Conditional Access export, an Intune export and a help-desk file that matches no source](../images/imports-1440-files-chosen.png)

![The result at 1440 px: 3 of 4 files imported for Ashby Dental Ltd (synthetic); the help-desk file was refused as not recognised and did not stop the others](../images/imports-1440-result.png)

The links above the table open the evidence page or the checklist of the client.
Every control that reads a source takes its status from the newest export of that
source (for devices, backups and the network, the newest export of each tool, see
[12. Export the cloud accounts with scripts](12-cloud-exports.md#import-the-files));
the others keep their status until their own export is imported, the public DNS check
runs again (for the mail controls it feeds), or their evidence passes its maximum age,
which turns the control Not checked. Home and the client
overview are scored on today's evidence, so they change at once. The score on the
clients list comes from the newest report, so make a report to carry the change there
([6. Reports and exports](06-reports-and-exports.md)).

**Supported exports**, under the form, lists every source a file can feed and
what kind of file each one is (CSV, JSON from Microsoft Graph, or either), with the **Microsoft 365 export script** button in
its head.

![Import evidence on a phone at 390 px](../images/imports-390.png)

## The profile editor, for an export with other column names

A tool whose export has other column names than the ones revrook expects is mapped
once per client in the **Profile editor** (in the Evidence group). The mapping is saved
for that client and recognised on Import evidence from then on, so the client's next
export of that tool is dropped there like any other; for its source, the saved mapping
wins over name matching. Another client with the same tool needs its own mapping.

![The profile editor at 1440 px](../images/profile-editor-1440.png)

1. **Client, source and file.** Choose the client, the source the file comes from
   (for example **Leavers list**) and drop the vendor export on the import
   area or choose it. CSV only, at most 20 MB. Press **Read the file**. The preview only
   reads the file; step 4 stores the profile, and the evidence is stored in step 5.
2. **Map the columns.** For each column of the source, choose the column of your file
   that holds it. Columns found by their name are chosen already; a column marked
   required must be in the file. **Update the preview** re-reads the file with the new
   mapping. Columns the importer never reads (serial numbers, client names) are not
   offered, and the page says how many were hidden.
3. **The first rows as revrook reads them.** The first 20 rows, with the result of each
   (**Read** or the reason it would be rejected). A user, a device or another identifier
   is shown as the client's pseudonym, the way it is stored. A time without a time zone
   is marked **UTC assumed**.
4. **Save the profile.** Give the mapping a **Profile name** (for example the tool and
   the client) and press **Save the profile**. A missing required column refuses the
   save and is listed by name.
5. **Import the file with a saved profile.** Choose the **Saved profile**, set **When
   the export was taken (UTC)** and press **Import the file**; or, from now on, drop
   the file on Import evidence, which recognises the saved mapping.

![The profile editor after reading a synthetic leavers file at 1440 px: the columns mapped, the first rows read with pseudonyms and UTC assumed, no profile saved yet](../images/profile-editor-preview-1440.png)

## The evidence page of a client

Open the client and its tab **Evidence and imports**.

![Evidence and imports of a client at 1440 px, some of its exports expired](../images/evidence-1440.png)

- The verdict band: the state of the client's evidence as one pill, with the sources,
  the current ones, the ones to refresh (an expired or stale export), the ones **Not
  imported yet** and **Items imported**: every evidence item of the client, each run of
  the public DNS check included, the same items **Everything imported** lists below.
- **Refresh these exports**: a numbered list in the order to work in, the oldest export
  first, then the sources never imported. A stale or expired export says to export it
  again; a source never imported says **Not imported yet** and asks for its first export.
- **Public DNS check**: the card that runs the check of the client's mail domains,
  once or every Monday ([11. The public DNS check](11-public-dns-check.md)).
- **Sources**: every source a control reads, with its newest export, the date it goes
  stale and its **Age**: the age in words over a bar, every bar on the same scale with
  a mark where the export goes stale. An export is measured by the strictest control that reads it, the way
  the checklist measures it: a device export goes stale after 7 days, not after the
  35 days of the store, so this page and the checklist agree. An export that is out of
  date counts for less, and for nothing at twice its maximum age
  ([scoring engine](../scoring-engine.md)).
- **Everything imported**: folded under **Everything imported (N items)**, N being the
  same number as **Items imported** in the verdict band; open it for every evidence
  item, newest first, with its type, capture date, state, revisions and
  size. A revision is a later import of the same export.
- **Open in Evidence Explorer**, at the top of the page, opens the explorer
  on this client ([8. The Evidence Explorer](08-scenes-rail-and-explorer.md#the-evidence-explorer)).

## Check the hash chains

A client's chain of evidence records starts when its first evidence is stored, so a
client without evidence has no chain yet; deleting such a client gives it a chain of
one record, the deletion. Each record stores the hash of the one
before it, so a record changed afterwards breaks the chain at that record, and a
record removed from the middle breaks it at the record after it.

1. Open **Evidence integrity** in the Evidence group.
2. Press **Check all chains** (or **Check again** once a check has run).
3. The verdict says how many chains are intact or broken, with the records and the
   time of the check; the table shows the chain of every client that has one, its
   result, its records and the hash of its latest record. The chains of deleted
   clients stay, by design, so the deletion itself can be proved; while they are
   intact they are folded into one line under the table, which opens to list them.

![Evidence integrity after a check at 1440 px: the twelve clients listed, all 54 chains intact with 420 records, and under the table the folded line of the 42 clients deleted on the installation pictured](../images/evidence-integrity-1440.png)

What the check proves: that nothing in the log changed after it was written. It does
not prove that the data in the source system was true, and it cannot see records cut
off the end of a chain; keep the latest record hash if you need that. The same check
runs from the command line as `verify-chain` ([operations](../operations.md#restore)).

Next: [4. The checklist and the notes of a control](04-checklist-and-control-notes.md).
