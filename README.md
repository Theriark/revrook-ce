<p align="center">
  <img src="app/static/brand/logo-mark-512x512.png" width="200" alt="Revrook logo">
</p>

<h1 align="center">Revrook CE</h1>

<p align="center">
  <strong>Your clients' exports in. A quarterly security review out.</strong><br>
  Community Edition · free & open source · self-hosted
</p>

<p align="center">
  <a href="https://github.com/Theriark/revrook-ce/releases"><img src="https://img.shields.io/badge/release-v27.0.0-4F5BD5" alt="Current release v27.0.0"></a>
  <a href="https://www.python.org/"><img src="https://img.shields.io/badge/python-3.12-blue" alt="Python 3.12"></a>
  <img src="https://img.shields.io/badge/PostgreSQL-16-336791?logo=postgresql&logoColor=white" alt="PostgreSQL 16">
  <img src="https://img.shields.io/badge/docker-compose-2496ED?logo=docker&logoColor=white" alt="Docker Compose">
  <img src="https://img.shields.io/badge/license-MIT-green" alt="MIT licence">
</p>

**Self-hosted client security posture, cyber insurance evidence and quarterly security reviews for small MSPs.**

Revrook CE is the free, open-source, self-hosted Community Edition of Revrook. You
export evidence from the tools you already run (Microsoft 365, your RMM, your backup
product, your firewall, training and leaver lists), drop the files on one page, and
Revrook checks them against 51 plain-language controls, scores each client with a lower
and an upper bound, and makes a quarterly security review and a cyber insurance
evidence pack for each client.

**Export → Import → Check → Score → Report**

**MIT licence · Docker Compose · PostgreSQL 16 · No outside account, no licence key**

[Quick Start](#-quick-start) · [Preview](#-preview) · [Evidence sources](#-evidence-sources) · [Guides](docs/guides/README.md) · [Releases](https://github.com/Theriark/revrook-ce/releases) · [Website](https://theriark.com/ecosystem/revrook/)

---

# 🚀 Quick Start

The current release is **v27.0.0**. The tested way to run it is the Compose stack of
this repository at the release tag: a PostgreSQL 16 database, the web role and the
worker. You need Docker with the Compose plugin and about 1 GB of free memory.

## 1. Clone the release

```bash
git clone --branch v27.0.0 https://github.com/Theriark/revrook-ce.git
cd revrook-ce
cp .env.example .env
```

## 2. Make keys that are yours

`.env.example` holds throwaway values that are fine for a first look and never for real
data. Make your own three values once, and keep a copy away from the server:

```bash
echo "SECRET_KEY=$(openssl rand -hex 32)"
echo "FERNET_KEY=$(openssl rand -base64 32 | tr '+/' '-_')"
echo "POSTGRES_PASSWORD=$(openssl rand -hex 24)"
```

Copy each printed line over the matching line of `.env` with an editor.
`FERNET_KEY` encrypts the pseudonym key of every client: **if you lose it, a restored
backup is useless**. The [install guide](docs/install.md) explains each key.

## 3. Start the stack

```bash
docker compose up --build --wait
docker compose ps
curl -fsS http://localhost:8080/readyz
```

`--wait` returns when the database, the web role and the worker are healthy. The web
role brings the database schema up to date by itself when it starts.

| Service | What it is |
|---|---|
| `db` | PostgreSQL 16, pinned by digest, with its own `db-data` volume |
| `web` | The web interface and the API on port 8080, read-only root filesystem |
| `worker` | The scheduler: expiry reminders, retention, DNS re-checks, snapshots |
| `evidence` volume | The kept files: exported reports and, if you keep them, the raw imports |

## 4. Create the administrator

Open `http://localhost:8080`. A new installation sends you to the first-run page, where
you choose the one administrator account. The page works only until that account
exists, so open it from a network only you can reach.

There is no default password.

## Optional: try it with demo data

The [quick start guide](docs/quick-start.md) goes from nothing to an exported quarterly
review in about ten minutes with invented clients:

```bash
bash scripts/demo.sh YOUR-USER-NAME
```

For a real installation, read [Install](docs/install.md): TLS in front, your own keys,
a backup taken and restored once, and the checklist before real data.

---

# 🚀 Project Status

| Property | Value |
|---|---|
| **Status** | v27.0.0 released, the first release of the Community Edition |
| **Current release** | **v27.0.0** ([release notes](docs/release-notes.md)) |
| **Release image** | `ghcr.io/theriark/revrook-ce:27.0.0` |
| **Licence** | MIT |
| **Python** | 3.12 |
| **Database** | PostgreSQL 16 (the only database Revrook supports) |
| **Ruleset** | PC-RULES v0.1: 51 controls in 8 domains |
| **Extension API** | version 1, frozen |
| **Accounts** | one administrator per installation |

Revrook is self-hosted: there is no hosted service. Nothing here should be read as a
claim of customers, certification or availability.

---

# 📸 Preview

Revrook CE is a desktop web application with a 3D view of each client's posture. The
captures below are live captures of the running application with the synthetic example
data of a seeded installation (an MSP called "Brightwater IT Services" and clients marked
"(synthetic)"), taken at 1440 px. The
[capture manifest](docs/images/README.md) lists the date, page, theme and SHA-256 of
every picture.

## Home: the client street

The mean score of every client with evidence, and the client street: one office per
client, as tall as its score and as wide as its number of people or devices; a building
in scaffolding has too little evidence for a score.

![Revrook CE Home at 1440 px, dark theme: the score gauge beside the 3D street of client offices and the company cards with each client's score and what costs it the most](docs/images/home-1440-dark.png)

## Evidence Explorer: the client ring

Every client against every control, or for one client which exports feed which
controls, and where the evidence behind a status is stale or missing.

![Revrook CE Evidence Explorer at 1440 px, dark theme: the evidence wall of one client, export blocks in the middle and a ring of control tiles coloured by status](docs/images/evidence-explorer-1440-dark.png)

## A client: the domain keep

The coverage of one client by domain: one block per domain, as wide as its weight in the
score, its controls stacked by status, beside how fresh the evidence is.

![Revrook CE client overview at 1440 px, dark theme: the 3D keep of the domains with Identity and MFA chosen and the coverage bars of each domain](docs/images/client-overview-1440-keep-chosen-dark.png)

## Import evidence

Every export of a client dropped on one page. Each file is recognised by its columns and
stored on its own, so a refused file stops none of the others.

![Revrook CE Import evidence at 1440 px, light theme: three of four files imported and one refused as not recognised](docs/images/imports-1440-result.png)

## The quarterly security review

The report a client receives: your business name and logo on the cover, the score dial,
the data sources it was built from and the ruleset snapshot, as one HTML file or a PDF.

![The cover of a Revrook CE quarterly security review: Brightwater IT Services, Kestrel Print Ltd (synthetic), score 18.8 out of 100, its data sources and the ruleset snapshot](docs/images/report-preview-file-1440.png)

## On a phone

The same pages work at 390 px: the navigation wraps under the brand and every card takes
the whole width.

| Home, 390 px | The client street, 390 px |
|---|---|
| ![Revrook CE Home on a 390 px phone screen, light theme](docs/images/home-390.png) | ![The score gauge and the client street on a 390 px phone screen, light theme](docs/images/home-390-rookery.png) |

The [guides](docs/guides/README.md) walk through every page with more pictures.

---

# What is Revrook?

**Revrook turns the exports a small MSP already has into a security posture, a
quarterly security review and a cyber insurance evidence pack for each client.**

The Community Edition runs on your own machine with no licence key, no outside account
and no paid service. You export evidence from the tools you already use and upload it;
Revrook checks it against 51 plain-language controls, scores the result with a lower and
an upper bound, and makes two reports per client: a quarterly security review and a
cyber insurance evidence pack, each as one HTML file that can also be downloaded as a
PDF.

It does not connect to your clients' tenants or devices. The files are the evidence, and
every evidence item keeps its date.

---

# 🐦 Why the name?

**Revrook** combines **rev**, the review it prepares every quarter, and the **rook**, a
watchful bird that lives in a rookery. In Revrook, your clients are that rookery: a
street of offices on Home, each one showing how well it is protected.

Review. Watch. Report.

---

# Why Revrook?

A quarterly review usually means copying numbers from a dozen consoles into a slide deck
and hoping nobody asks where a figure came from. Revrook gives that work one path.

| By hand | Revrook |
|---|---|
| Numbers copied from each console | Exports imported as they are, each recognised by its columns |
| "Is this still true?" | Every evidence item carries its own date, and old evidence is never counted as current |
| One score, nobody knows how | A lower and an upper bound, from controls written in plain language |
| A finding with no next step | Each control says what was checked and the usual next step |
| User and device names in the deck | Identifiers replaced by a per-client pseudonym before anything is stored |
| An insurer's questionnaire from scratch | A cyber insurance evidence pack from the same evidence |
| "Who changed this?" | Append-only audit and evidence logs with a hash chain |

---

# ✨ Features

## Evidence

- one import page for every export of a client, each file checked and stored on its own;
- 11 file sources plus the public DNS check (see [Evidence sources](#-evidence-sources));
- saved column mappings in the profile editor for an RMM, backup or network product with
  its own column names;
- several tools per source: the device, backup and network exports count the newest file
  of each tool together;
- a read-only PowerShell script that writes the six Microsoft 365 files of a tenant;
- read-only export scripts for AWS, Google Cloud, Cloudflare, UniFi, Checkmk and Xen
  Orchestra;
- identifiers (users, devices, domains) replaced by the client's pseudonym before
  anything is written;
- hash chains over the evidence, checked on the Evidence integrity page.

## Controls and scores

- 51 plain-language controls in 8 domains, 3 of them gate controls that cap the score;
- every control is **Protected**, **Needs attention**, **Not protected** or **Not
  checked**, and a claim needs current dated evidence;
- a score from 0 to 100 with a lower and an upper bound, and **What moves the score**:
  the points each client earns and the controls that cost it the most;
- an exceptions register for a gap a client knowingly accepts;
- the checklist of a client with search, filters and notes a report prints.

## Reports

- a quarterly security review and a cyber insurance evidence pack per client;
- your business name and logo on the cover, the ruleset version named on every report;
- one self-contained HTML file, or **Download PDF** printed by the headless browser in
  the image;
- an export history that keeps each exported file as it was sent.

## Web interface

- Home with the client street, the clients list with filters and bulk actions, a client
  overview with the domain keep, and the Evidence Explorer;
- the 3D view opens hidden and is drawn only when you ask for it; the tables below every
  scene carry the same facts;
- light and dark themes, a folding side rail, layouts from phone to desktop;
- an Account page for display name, picture, password and theme;
- a glossary of every word the interface uses.

## Operations

- a worker for expiry reminders by mail, retention, weekly DNS re-checks and snapshots;
- a System page with the worker state and a stale-worker banner;
- a data export of the installation as one zip of CSV files, and deleting a client;
- health and readiness routes, metrics and an optional heartbeat;
- a backup and a script that proves the backup restores.

## Security

- one administrator account, created on the first-run page; no default password;
- passwords hashed with Argon2id; five failed sign-ins lock the account for five minutes;
- signed HttpOnly SameSite session cookies, Secure behind HTTPS;
- CSRF protection on every form and strict response headers;
- each client's pseudonym key encrypted with your `FERNET_KEY`;
- audit and evidence tables that refuse UPDATE and DELETE inside the database;
- read-only root filesystem for web and worker.

---

# 🔌 Evidence Sources

Revrook reads files you export; it never signs in to a client's tenant or devices. Each
source has a contract of columns, and the [importers page](docs/importers.md) says how
each one is exported.

| Source | Key | Where it comes from |
|---|---|---|
| Microsoft Entra registration | `entra-registration` | Microsoft 365 export script |
| Microsoft Secure Score | `secure-score` | Microsoft 365 export script |
| Intune devices | `intune-devices` | Microsoft 365 export script |
| Conditional Access policies | `conditional-access` | Microsoft 365 export script |
| Directory roles | `directory-roles` | Microsoft 365 export script |
| Exchange Online settings | `exchange-export` | Microsoft 365 export script |
| Device inventory, patch and antivirus | `device-inventory` | Your RMM, or the Checkmk and Xen Orchestra scripts |
| Backup jobs | `backup-export` | Your backup product, or the Xen Orchestra script |
| Network and firewall rules | `network-export` | Your firewall, or the AWS, Google Cloud, Cloudflare and UniFi scripts |
| Training completions | `training-csv` | Your training platform |
| Leavers list | `leavers-csv` | Your HR or ticket system |
| Public DNS check | `dns-check` | Revrook asks the public DNS for SPF, DKIM and DMARC itself |

The six Microsoft 365 files come from one read-only script
([guide 10](docs/guides/10-microsoft-365-export.md)); the cloud and office-tool scripts
are in [guide 12](docs/guides/12-cloud-exports.md); the DNS check runs once or every
Monday from a client's evidence page ([DNS check](docs/dns-check.md)).

---

# 📋 What the output is

Revrook produces a configuration evidence summary. It is not a certification, audit or
legal advice. Every evidence item shows its evidence date, and the cover of every report
names the ruleset version used to produce its results; the scores on Home, the clients
list and a client overview do not name it.

**Scores are uncalibrated design choices.** The weights, thresholds and bands of the
ruleset are our own written-down judgement. They have not been calibrated against real
incidents, insurers or auditors. Read a score to compare a client with its own earlier
state and to see what to fix first, not as a measurement.

**Mappings to outside frameworks are unverified unless marked.** Controls carry pointers
to NIST CSF 2.0, NIST SP 800-171, CIS Controls, ISO/IEC 27001, Cyber Essentials and NIS2
identifiers. No row has been verified yet, and a report prints an outside identifier only
for a row that a person has marked verified, so today it prints none
([mapping verification](docs/mapping-verification.md)).

---

# 🧩 Core Concepts

## Client

One customer of the MSP. Each client has its own evidence, its own pseudonym key and its
own reports.

## Evidence

One imported file, or one public DNS check, with the time it was exported. The checks
always run on the newest export of every source.

## Control

One plain-language statement such as "every administrator has MFA", with the fields it
reads, its weight and the age after which its evidence is stale. The
[control library](docs/controls.md) lists all 51.

## Domain

A group of controls with a weight in the score: Identity and MFA (22), Backup and
recovery (16), Devices and patching (14), Email security (12), Governance and people
(12), Endpoint protection (10), Logging and monitoring (8) and Network (6).

## Score

A number from 0 to 100 with a band from Critical to Strong. Unknown and stale controls
score nothing, so the score is a lower bound; the best case sets them to a pass and is
the upper bound. A gate control that fails caps the score. See [scoring](docs/scoring.md)
and the [scoring engine](docs/scoring-engine.md).

## Exception

A gap a client knowingly accepts, recorded with its owner, reason, compensating control
and review date ([guide 5](docs/guides/05-exceptions.md)).

## Report

A snapshot of one client's results for a period, rendered as a quarterly security review
or a cyber insurance evidence pack ([reports](docs/reports.md)).

---

# 🏗️ Architecture

```text
Exports from the tools you run          Public DNS
(Microsoft 365, RMM, backup,                 |
 firewall, training, leavers)                |
        |                                    |
        v                                    v
+------------------------------------------------+
| Import page + saved column mappings            |
| each file recognised by its columns            |
+------------------------------------------------+
        |
        v
+------------------------------------------------+
| Importers: facts only, identifiers replaced    |
| by the client's pseudonym, hash-chained log    |
+------------------------------------------------+
        |
        v
+------------------------------------------------+
| Check engine: 51 controls, ruleset PC-RULES    |
+------------------------------------------------+
        |
        v
+------------------------------------------------+
| Scoring engine: lower and upper bound,         |
| snapshots per report                           |
+------------------------------------------------+
        |
        v
 Quarterly security review / insurance evidence pack
 (HTML, PDF)
```

The stack:

```text
browser <-> web (FastAPI, port 8080) <-> PostgreSQL 16
                    |                      ^
                    +-> /data/evidence     |
                                           |
            worker (reminders, retention, DNS re-checks, snapshots)
```

---

# ⚡ Design Principles

## Evidence has a date

A control is only **Protected** with current dated evidence. Evidence without a date, or
older than the control allows, is **Not checked**, never quietly counted.

## Honest about what it does not know

An unknown control scores nothing and widens the gap to the best case instead of being
guessed. Seven controls read fields no Community Edition importer provides, and they stay
**Not checked** in the open.

## Names stay with the MSP

An importer never stores a personal identifier: the evidence store replaces each user,
device or domain with the client's pseudonym before anything is written.

## Nothing is rewritten

Audit events and the evidence log are append-only inside the database, and each report
is built from a stored snapshot.

---

# ⚙️ Configuration

Three values in `.env` are required by the Compose file:

```bash
SECRET_KEY=...         # signs the session cookie, at least 16 characters
FERNET_KEY=...         # encrypts each client's pseudonym key, 32 bytes URL-safe base64
POSTGRES_PASSWORD=...  # the compose database, letters and digits only
```

Everything else is an environment variable with a default: the mail relay of the
reminders, retention, limits, metrics, the heartbeat and the DNS resolver.
[Configuration](docs/configuration.md) lists every one. The business name, the logo on
the cover of the reports and the address that receives reminders are set in the web
interface, under **Settings**.

---

# 🛡️ Production Deployment

Revrook speaks plain HTTP on port 8080 and does not terminate TLS. Put a reverse proxy in
front (Caddy, nginx, Traefik or the one your host already has) and set `BASE_URL` to its
`https://` address: the session cookie is then marked `Secure` and every response
carries `Strict-Transport-Security`.

Before real data:

- the keys in `.env` are yours and stored away from the server;
- the database password is not the sample one;
- a reverse proxy with TLS is in front, and `BASE_URL` is its `https://` address;
- you made the administrator account yourself, from a network only you can reach;
- a backup was taken and restored once on another machine.

See [Install](docs/install.md), [Security](docs/security.md) and the
[security review](docs/security-review.md).

---

# 💾 Backup and Restore

A backup is the database and the evidence folder taken together, plus the two keys kept
somewhere else:

```bash
mkdir -p backup
docker compose exec -T db pg_dump -U revrook -d revrook -Fc > backup/revrook.dump
docker compose cp web:/data/evidence/. backup/evidence
```

The pseudonym keys in the dump are encrypted with `FERNET_KEY` and are useless without
it. [Operations](docs/operations.md) has the restore steps and a script that proves a
backup restores; [Upgrade](docs/upgrade.md) covers moving to a newer version and going
back.

---

# 🚢 Releases

Each release is one image, built once for the commit Stage tested and published as
`ghcr.io/theriark/revrook-ce:<version>` without a rebuild. The Git tag `v<version>` and
the GitHub Release name the release candidate, the commit and the image digest. The
application shows its version, with the build commit beside it, on the System page.

See the [release notes](docs/release-notes.md), the [CHANGELOG](CHANGELOG.md), the
[release process](docs/release-candidate.md) and the [CI/CD flow](docs/ci-cd.md).

---

# ⚠️ Known Limits

The release keeps these limits in the open
([release notes](docs/release-notes.md#known-limits)):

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

---

# 📚 Documentation

Start with the [guides](docs/guides/README.md): step by step, with live screenshots, for
every flow of the web interface.

| Page | What it holds |
| --- | --- |
| [Quick start](docs/quick-start.md) | From nothing to an exported quarterly review, with demo data |
| [Install](docs/install.md) | Running it for real: keys, compose, TLS and a checklist |
| [Configuration](docs/configuration.md) | Every environment variable with its default |
| [Upgrade](docs/upgrade.md) | Moving to a newer version, and going back |
| [Operations](docs/operations.md) | Worker, reminders, retention, limits, metrics, backup and restore |
| [Security](docs/security.md) | Sign-in and security design |
| [Security review](docs/security-review.md) | The security checklist and its findings |
| [Controls](docs/controls.md) | The control library and the check engine |
| [Scoring](docs/scoring.md) | The scoring decisions and the sensitivity result |
| [Scoring engine](docs/scoring-engine.md) | The scoring engine and snapshots |
| [Importers](docs/importers.md) | How each source is exported and imported |
| [DNS check](docs/dns-check.md) | The public SPF, DKIM and DMARC check |
| [Reports](docs/reports.md) | The two reports, their export and their PDF |
| [Mapping verification](docs/mapping-verification.md) | Mapping policy, source versions and the register of verified rows |
| [Extension API](docs/extension-api.md) | Extension API version 1 |
| [Licences](docs/licences.md) | Licences of the dependencies |
| [Development](docs/development.md) | Development guide |
| [Design system](docs/design-system.md) | Tokens, shell and components of the web interface |
| [Evidence Explorer](docs/evidence-explorer-preview.md) | The client ring of every client against every control, and the evidence wall of one client |
| [Testing](docs/testing.md) | Testing notes |
| [CI/CD](docs/ci-cd.md) | CI/CD flow and known gaps |
| [Release process](docs/release-candidate.md) | Status, how a release is made and the history of the release candidates |
| [Release notes](docs/release-notes.md) | The notes of each release, what it holds and its known limits |
| [Screenshots](docs/images/README.md) | The capture manifest of every picture |

Changes are listed in the [CHANGELOG](CHANGELOG.md).

---

# 🤝 Contributing

Contributions keep behaviour, tests and documentation aligned: the documentation is
tested like code. Read [CONTRIBUTING.md](CONTRIBUTING.md) and the
[development guide](docs/development.md) before opening a pull request.

Report a vulnerability privately, as described in [SECURITY.md](SECURITY.md).

---

# 📄 License

Revrook CE is the Community Edition, released under the MIT licence. See
[LICENSE](LICENSE). Bundled third-party files keep their own licences, listed in
[NOTICE](NOTICE) and [docs/licences.md](docs/licences.md). What an installation adds goes
in through the documented [extension API](docs/extension-api.md).

Powered by **Theriark**.
