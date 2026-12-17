# Guides

Step-by-step tutorials for every flow of the revrook Community Edition web interface,
in the order a new installation meets them. Every picture is a capture of a seeded
installation with synthetic example data, with the 3D view shown (except one picture
of guide 8 that shows it hidden).

Pictures at 1440 px are the desktop view; pictures at 768 px and 390 px are labelled as
tablet and phone views in their captions. The pictures are in
[docs/images](../images/README.md); its README and the capture manifest list the date,
page, viewport and theme of each picture, its SHA-256 and the guide that uses it. What the output is, and is
not, is in the [README](../../README.md): a configuration evidence summary, not a
certification.

| Guide | What you do |
| --- | --- |
| [1. First start and sign-in](01-first-start.md) | Create the one administrator, sign in, set the business name, sign out |
| [2. Home and clients](02-clients-and-home.md) | Read the dashboard, the client street and what moves the score, read the score chart with few reports, add a client, open its overview |
| [3. Import evidence](03-import-evidence.md) | Drop every export of a client on the import page and read what happened to each file, map a vendor export in the profile editor, read the evidence page, check the hash chains |
| [4. The checklist and the notes of a control](04-checklist-and-control-notes.md) | Read the 51 controls, search, filter and order them, open a control in the drawer, write the four lines a report prints |
| [5. Exceptions](05-exceptions.md) | Record that a client knowingly accepts a gap, and close it later |
| [6. Reports and exports](06-reports-and-exports.md) | Choose the period, write the details, make the report, preview and export it, read the rendered review on a screen or a phone, find it in the export history |
| [7. Settings, System and the glossary](07-settings-system-and-glossary.md) | The fixed facts of the installation, the worker, the data export, deleting a client, the glossary and the problem page |
| [8. Scenes, the folded rail and the Evidence Explorer](08-scenes-rail-and-explorer.md) | Show the 3D view, read and steer the client street and the domain keep, hide the scenes again, fold the rail, choose the theme, explore which exports feed which controls |
| [9. The top bar, the filters in use and bulk actions](09-top-bar-filters-and-bulk-actions.md) | Find a page and a client from the top bar, remove the filters of the clients list, make reports for, download or delete several clients at once |
| [10. Export Microsoft 365 with the script](10-microsoft-365-export.md) | Run the read-only PowerShell script that writes the six Microsoft 365 files of a tenant, and drop them on Import evidence |
| [11. The public DNS check](11-public-dns-check.md) | Run the SPF, DKIM and DMARC check of a client's mail domains from its evidence page, once or every Monday, and read its result |
| [12. Export the cloud accounts and the office tools with scripts](12-cloud-exports.md) | Run the read-only script of a cloud (AWS, Google Cloud, Cloudflare) or an office tool (UniFi, Checkmk, Xen Orchestra) that writes its firewall rules or published tunnel hostnames, servers and backups as revrook CSV files, and drop them on Import evidence beside the client's other tools |

Every guide uses the same seeded installation and its administrator account
(`revrook-admin`). The clients ("Kestrel Print Ltd (synthetic)", "Ashby Dental Ltd
(synthetic)", the example clients and the others) and the leavers file in the pictures
are synthetic example data; the business name of the installation pictured is
"Brightwater IT Services", a made-up name.
Nothing in them is a real customer, a real address or a credential. The files imported
for guide 3 are invented too (two leavers at `seed.example.invalid`, a synthetic
Conditional Access and Intune export, and a help-desk file that matches no source). The
installation has one account, its administrator. **Recent changes** on Home stays out of
the pictures: its older rows keep the name of a sign-in account the development seed
made before it stopped making accounts, as history (see the capture manifest).
**Recent changes** of a client overview is pictured: there it names only
`revrook-admin`.
