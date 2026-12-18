# 7. Settings, System and the glossary

## Settings

Open **Settings** in the Administration group.

![Settings at 1440 px](../images/settings-1440.png)

Under the name and the reminder address, **Your logo** takes a picture file of your
business (PNG, JPEG or WebP, up to 200 KB). **Upload logo** saves it: the cover of
every report then prints it above your business name, on a white plate, and the
cover preview beside the form shows it. **Remove logo** takes it away again. No logo
is saved on the installation pictured.

- **Your business**: the name printed on every report and the address the evidence
  expiry reminders go to. **Save** stores these two; the logo has its own **Upload
  logo** and **Remove logo** under **Your logo**. Everything else on the page is
  read-only. Beside the form, **Cover of the quarterly security review** shows the saved name as the cover of every
  report prints it.
- **Fixed by the rules and the installation**, shown so you know what every report says
  and keeps: the disclaimer in every report, the retention and limits of the
  installation (raw files after import, reports and snapshots, largest import; these
  are environment variables, [configuration](../configuration.md)), the weights of the
  eight domains under the rules PC-RULES 0.1 (each weight also drawn as a bar), everyone who can sign in (the one
  administrator) and the note that a mapping to another framework is shown in a report
  only after a person has checked it against its source. None is shown until then
  ([mapping verification](../mapping-verification.md)).

The picture stops above the weights of the domains and **Users and mappings**. That
card lists who can sign in: the one administrator of the installation. An account that
can no longer sign in is not listed.

## System

Open **System** in the Administration group.

![System at 1440 px](../images/system-1440.png)

- The verdict band says whether the worker is running, the newest heartbeat, when the
  banner appears (90 seconds without a report), the schedules and the role of this
  process. The purpose line names the version the application reports
  (`27.0.0`) and, after it, the
  commit the image was built from (`build` and its first twelve characters).
- **Schedules**: what the worker runs, all times UTC, each with its name, its kind and when it
  runs in words (for example Mondays at 05:00 UTC), whether it is on, and its last and next run. The two daily schedules, **Expiry reminders** at
  06:00 UTC and **Retention clean-up** at 03:30 UTC, are created by the worker
  ([operations](../operations.md#the-worker)); a weekly schedule shown as **Public DNS
  check of** and the client's name is added the first time a client's DNS check is run from its evidence page with the weekly box ticked; a
  later run without the box switches it off, and it stays listed with no next run
  ([11. The public DNS check](11-public-dns-check.md)).
- **Reminders and outside services**: one tile each for the mail relay, the reminder
  address, the outside heartbeat and the metrics endpoint, saying whether it is set.
- **Your data**: **Download all data as CSV files** is one zip of CSV files: the clients
  by name, their evidence, facts, reports, exceptions, export history and schedules
  (with the names given to them), and the audit trail. Two names a person types are
  included: client names and schedule names. It leaves out user accounts, password
  hashes and API tokens, who made each audit entry, the pseudonym keys of the clients,
  the other text people typed in the pages (notes, reviewer names, exception owners,
  reasons and compensating controls, report notes), the kept files, the business
  settings and the import profiles. For a full
  backup that restores, copy the database and the evidence folder instead
  ([operations](../operations.md#backup)). **Check the evidence hash chains** opens the
  integrity page ([3. Import evidence](03-import-evidence.md#check-the-hash-chains)).
- **Delete a client**: a grid of buttons, one per client. Press **Delete** *client* (for example **Delete Example Client
  Ltd**) to open the confirmation, type the exact name of the client in the
  field it shows and press **Delete** *client* **for good**. Its evidence, facts,
  reports, exports, kept files and pseudonym key go for good; its audit entries and its
  hash chain remain. This cannot be undone.

## The glossary

Open **Glossary** in the account menu (your name at the top right): the words revrook uses, each explained
once, in the order you meet them (pack date, evidence, the three evidence types,
freshness, coverage, best case, lower bound, gate control, the four statuses, Needs
work, exception, QBR, MFA, SPF, DKIM and DMARC, snapshot), and what a report is. **Every
term** on the left is an index in four chapters; each term has its own address, so a
link can open the glossary at that term.

![The glossary at 1440 px](../images/glossary-1440.png)

## When a page does not exist

An address that answers nothing or an id that was deleted or is not a number (404), a
method a page does not take (405), a form sent with a missing or out-of-date security
token (403), a file that is too large (413) or a value of the wrong form for a page
(422) shows the problem page with the status code, the message and two ways back
(**Home** and **Back to the clients**). A form that checks what was typed, such as
Settings, the public DNS check card and the first-run form, comes back itself with
the message and status 422 instead. The profile editor, given a file over the upload
limit that still fits the request, shows the message in place with status 413; a
larger request gets the short refused box in place with script, or the problem page
without it. The API, the probes and the static files keep
their JSON answers, and so does a theme or rail value the switch does not offer or a
number too large for the database (both 422).

![The problem page for a missing client at 1440 px](../images/not-found-1440.png)
