# revrook-ce

Revrook Community Edition (CE): self-hosted client security posture, insurance evidence and QBR reporting for small MSPs.

Licensed under the [MIT licence](LICENSE).

## Status

Version 27.0.0, the first release of the Community Edition ([release notes](docs/release-notes.md)). It is self-hosted: there is no hosted service. Nothing here should be read as a claim of customers, certification or availability.

## What this repository is

This is the Community Edition (CE) and nothing else. Its code is under the MIT licence (bundled third-party files keep their own licences, listed in [NOTICE](NOTICE) and [docs/licences.md](docs/licences.md)), it runs on your own machine with no licence key, no outside account and no paid service, and it holds no code and no names that belong to a later or paid edition. What an installation adds goes in through the documented extension API (version 1, [docs/extension-api.md](docs/extension-api.md)).

You export evidence from the tools you already use (device, backup, network, training, leaver, mail and Microsoft 365 exports) and upload it. Revrook checks it against 51 plain-language controls, scores the result with a lower and an upper bound, and makes a quarterly security review and a cyber insurance evidence pack for each client, each as one HTML file.

The Community Edition has one account: the administrator, created on the first-run page the first time a new installation is opened. There is no user management in CE (no further accounts, roles or invitations); this is by design, not a gap.

## What the output is

Revrook produces a configuration evidence summary. It is not a certification, audit or legal advice. Every evidence item shows its evidence date, and the cover of every report names the ruleset version used to produce its results; the scores on Home, the clients list and a client overview do not name it.

**Scores are uncalibrated design choices.** The weights, thresholds and bands of the ruleset are our own written-down judgement. They have not been calibrated against real incidents, insurers or auditors. Read a score to compare a client with its own earlier state and to see what to fix first, not as a measurement.

**Mappings to outside frameworks are unverified unless marked.** Controls carry pointers to NIST CSF 2.0, NIST SP 800-171, CIS Controls, ISO/IEC 27001, Cyber Essentials and NIS2 identifiers. No row has been verified yet, and a report prints an outside identifier only for a row that a person has marked verified, so today it prints none ([docs/mapping-verification.md](docs/mapping-verification.md)).

## Try it

The [quick start](docs/quick-start.md) takes you from nothing to an exported quarterly review in about ten minutes, with invented demo data: start the stack with `docker compose up --build --wait`, make the first account, then run `bash scripts/demo.sh YOUR-USER-NAME`.

## What it looks like

Live captures of the running application, with the 3D view shown and the synthetic
example data of the seeded installation only: the phone view of Home and the coverage
picture were taken on 2026-12-11, the other pictures on 2026-12-15
([capture manifest](docs/images/README.md)).

**Home**: the title and the one primary action on the page, the four stat cards as one
ledger, **Needs work** beside the score over time, and under **What moves the
score** the gauge of the mean score beside the client street, one office per client,
its building picked by its score in fixed steps (below 25, 25 to 50, 50 to 75, 75 to 90, 90 and over, not the score bands) and as wide as its number of people or devices. The 3D view
opens hidden and is drawn once **Show the 3D view** is pressed, as here
([guide 2](docs/guides/02-clients-and-home.md),
[guide 8](docs/guides/08-scenes-rail-and-explorer.md)).

![What moves the score on Home, the gauge beside the client street, at 1440 px, dark theme](docs/images/home-1440-dark.png)

**Import evidence**: every export of a client dropped on one page, each file recognised
by its columns and stored on its own, so a refused file stops none of the others
([guide 3](docs/guides/03-import-evidence.md)); the six Microsoft 365 files come from
one read-only script ([guide 10](docs/guides/10-microsoft-365-export.md)).

![The result of an import at 1440 px, light theme: three of four files imported, one refused as not recognised](docs/images/imports-1440-result.png)

**What moves the score**: the hundred points of each client split into what it earns
and what costs it the rest, with the controls that cost the most
([guide 2](docs/guides/02-clients-and-home.md#what-moves-the-score)).

![The score drivers on Home at 1440 px, dark theme](docs/images/home-1440-drivers-dark.png)

**A client overview**: the domain keep in the coverage card, one block per domain built
of its controls by status, with a domain chosen from the keyboard; the bars under it
carry the same facts.

![The domain keep of a client overview at 1440 px, dark theme](docs/images/client-overview-1440-keep-chosen-dark.png)

**Clients**: the filters in use as chips and the bulk actions, with three clients
chosen ([guide 9](docs/guides/09-top-bar-filters-and-bulk-actions.md)).

![The clients list with three clients chosen at 1440 px, light theme](docs/images/clients-1440-selected.png)

**Evidence Explorer**: every client against every control on the client ring, offices
and control tiles; for one client, which evidence exports feed which controls.

![The Evidence Explorer at 1440 px, light theme](docs/images/evidence-explorer-1440.png)

### On a phone

The same pages at 390 px: the navigation wraps onto three rows under the brand, the
tabs of a client are a strip that scrolls sideways with a cue at its edge, and every
card and table row takes the whole width
([guide 2](docs/guides/02-clients-and-home.md)).

![Home on a phone at 390 px, light theme](docs/images/home-390.png)

![The gauge and the client street on a phone at 390 px, light theme](docs/images/home-390-rookery.png)

## Documentation

| Page | What it holds |
| --- | --- |
| [docs/quick-start.md](docs/quick-start.md) | From nothing to an exported quarterly review, with demo data |
| [docs/install.md](docs/install.md) | Running it for real: keys, compose, TLS and a checklist |
| [docs/configuration.md](docs/configuration.md) | Every environment variable with its default |
| [docs/upgrade.md](docs/upgrade.md) | Moving to a newer version, and going back |
| [docs/operations.md](docs/operations.md) | Worker, reminders, retention, limits, metrics, backup and restore |
| [docs/security.md](docs/security.md) | Sign-in and security design |
| [docs/security-review.md](docs/security-review.md) | The security checklist and its findings |
| [docs/controls.md](docs/controls.md) | The control library and the check engine |
| [docs/scoring.md](docs/scoring.md) | The scoring decisions and the sensitivity result |
| [docs/scoring-engine.md](docs/scoring-engine.md) | The scoring engine and snapshots |
| [docs/importers.md](docs/importers.md) | How each source is exported and imported |
| [docs/dns-check.md](docs/dns-check.md) | The public SPF, DKIM and DMARC check |
| [docs/reports.md](docs/reports.md) | The two reports, their export and their PDF |
| [docs/mapping-verification.md](docs/mapping-verification.md) | Mapping policy, source versions and the register of verified rows |
| [docs/extension-api.md](docs/extension-api.md) | Extension API version 1 |
| [docs/licences.md](docs/licences.md) | Licences of the dependencies |
| [docs/development.md](docs/development.md) | Development guide |
| [docs/design-system.md](docs/design-system.md) | Tokens, shell and components of the web interface |
| [docs/evidence-explorer-preview.md](docs/evidence-explorer-preview.md) | The Evidence Explorer: it opens on the client ring of every client against every control, and shows the evidence wall of one client |
| [docs/testing.md](docs/testing.md) | Testing notes |
| [docs/ci-cd.md](docs/ci-cd.md) | CI/CD flow and known gaps |
| [docs/release-candidate.md](docs/release-candidate.md) | Status, how the first release is made and the history of the release candidates |
| [docs/release-notes.md](docs/release-notes.md) | The notes of each release (27.0.0 is the first), what it holds and its known limits, with the earlier candidates as history |
| [docs/guides/README.md](docs/guides/README.md) | Step-by-step guides for every flow, including the import page, the Microsoft 365 export script, the public DNS check, the scenes, the folded rail, the Evidence Explorer, the top bar, the checklist tools, the score drivers and the bulk actions, with live screenshots ([docs/images](docs/images/README.md)) |

Changes are listed in the [CHANGELOG](CHANGELOG.md).

## Known limits

The release keeps these limits in the open ([docs/release-notes.md](docs/release-notes.md#known-limits)):

1. The 321 mapping rows to outside frameworks are unverified, so no report prints an outside identifier.
2. Seven controls (PC-ACC-06, PC-ACC-07, PC-BCK-02, PC-DEV-06, PC-END-03, PC-END-05 and PC-GOV-06) read fields no Community Edition importer provides.
3. Manual evidence (manual artefacts and attestations) can be recorded through the API but does not count in the scoring or the reports yet, and 27.0.0 has no way to mark a control not applicable, so those seven controls, the eight manual-only controls and PC-LOG-02 (whose log-retention table does not exist yet) stay Not checked.
4. The Community Edition has one administrator account and no command to add an account or reset a lost password.
5. The web interface cannot list or revoke an API token.
6. A preview reads the open exceptions of today, so a later preview of an older report prints an exception recorded after its snapshot; the export history keeps each exported file as it was sent for `PACK_RETENTION_MONTHS` after the export (25 by default), then deletes it.
7. The bulk actions of the clients list run one client after another in the browser, and a deletion takes ten clients at most.
8. The score drivers and the scores on Home and the client overview are worked out from today's evidence, not read from a stored report; the clients list and Score over time show the stored reports.
9. The run of the Microsoft 365 export script is not pictured: it runs on the MSP's own machine against a tenant.
10. Branch protection on the repository has not been set.

## Contributing and security

- Contribution rules: [CONTRIBUTING.md](CONTRIBUTING.md)
- Reporting a vulnerability: [SECURITY.md](SECURITY.md)
- CI/CD flow and known gaps: [docs/ci-cd.md](docs/ci-cd.md)

## Running it

- Install and first start: [docs/install.md](docs/install.md)
- Worker, reminders, retention, metrics, backup and restore: [docs/operations.md](docs/operations.md)
