# Dependency licences

revrook CE is MIT licensed. This file records the licence of every direct
runtime dependency and of httpx, read from the LICENSE file in the project's own
source repository, and the decision on the database driver. The licences of the
other direct development dependencies have not been read (see
[Packages not yet read](#packages-not-yet-read)). Datasets are recorded separately
in `LICENSES-CONTENT.md`.

Policy (CI check 6, the SPDX licence audit): MIT, MIT-0, BSD-2-Clause, BSD-3-Clause, Apache-2.0,
ISC, PSF-2.0, Python-2.0, CNRI-Python, 0BSD, Unlicense and CC0-1.0 are allowed;
MPL-2.0 only for development packages. LGPL, GPL, AGPL, SSPL and unknown
licences fail, transitive packages included. `tools/licence_audit.py` enforces
this on the installed packages; psycopg must not appear in the lock file. The audit
reads Python packages; the programs the image installs from Debian are recorded in
[System packages of the image](#system-packages-of-the-image).

## Direct runtime dependencies

"Date read" is the day the LICENSE file was read at its source. The files were
read on 2026-10-17, those of jsonschema on 2026-10-18 and of markupsafe on 2026-10-19,
from the default branch of the repository named in the
"LICENSE file read" column.

| Dependency | SPDX identifier | LICENSE file read | Date read | Notes |
| --- | --- | --- | --- | --- |
| alembic | MIT | sqlalchemy/alembic `LICENSE` | 2026-10-17 | |
| argon2-cffi | MIT | hynek/argon2-cffi `LICENSE` | 2026-10-17 | |
| asyncpg | Apache-2.0 | MagicStack/asyncpg `LICENSE` | 2026-10-17 | Driver chosen by the spike below. |
| charset-normalizer | MIT | jawah/charset_normalizer `LICENSE` | 2026-10-17 | |
| cryptography | Apache-2.0 OR BSD-3-Clause | pyca/cryptography `LICENSE` | 2026-10-17 | The file offers either licence (LICENSE.APACHE or LICENSE.BSD). Those two files were not opened. |
| dnspython | ISC | rthalley/dnspython `LICENSE` | 2026-10-17 | Permissive. The public DNS check uses dnspython for SPF, DKIM and DMARC lookups. The file also carries a second ISC-style notice for code from Nominum and Google. |
| fastapi | MIT | fastapi/fastapi `LICENSE` | 2026-10-17 | |
| greenlet | MIT AND PSF-2.0 | python-greenlet/greenlet `LICENSE` | 2026-10-17 | Required by SQLAlchemy's asyncio support (SQLAlchemy 2.1 does not install it on its own). The file is MIT; a few platform source files derive from Stackless Python and carry the PSF licence (`LICENSE.PSF`, not opened). Both identifiers are on the allow-list. |
| itsdangerous | BSD-3-Clause | pallets/itsdangerous `LICENSE.txt` | 2026-10-17 | Re-read at tag 2.2.0 for the lock: three-clause BSD, Copyright 2011 Pallets. The package metadata only says "BSD License", so it is recorded in `licence-exceptions.txt`. |
| jinja2 | BSD-3-Clause | pallets/jinja `LICENSE.txt` | 2026-10-17 | Re-read at tag 3.1.6 for the lock: three-clause BSD, Copyright 2007 Pallets. The package metadata only says "BSD License", so it is recorded in `licence-exceptions.txt`. |
| markupsafe | BSD-3-Clause | pallets/markupsafe `LICENSE.txt` | 2026-10-19 | Imported directly by `app/reports/render.py` (the stylesheets are marked as safe text), so it is listed here and in `requirements.in`; it was already installed as a dependency of jinja2. The file is the three-clause BSD text, Copyright 2010 Pallets, read at commit 4e11127 of the default branch. |
| jsonschema | MIT | python-jsonschema/jsonschema `COPYING` | 2026-10-18 | Added for the validation of the control file. The file is the MIT text, Copyright (c) 2013 Julian Berman. Its own dependencies (attrs, jsonschema-specifications, referencing, rpds-py) are transitive: their licences are checked by the audit (check 6) from package metadata and their LICENSE files have not been read. |
| pydantic | MIT | pydantic/pydantic `LICENSE` | 2026-10-17 | |
| python-multipart | Apache-2.0 | Kludex/python-multipart `LICENSE.txt` | 2026-10-17 | The file keeps the template copyright line `[yyyy] [name of copyright owner]`. |
| PyYAML | MIT | yaml/pyyaml `LICENSE` | 2026-10-17 | |
| sqlalchemy | MIT | sqlalchemy/sqlalchemy `LICENSE` | 2026-10-17 | |
| uvicorn | BSD-3-Clause | encode/uvicorn `LICENSE.md` | 2026-10-17 | |

## Transitive runtime package that needed a policy decision: cffi (MIT-0)

cffi is not a direct dependency. argon2-cffi-bindings requires it. Its metadata
declares the SPDX expression `MIT-0` and its LICENSE file (python-cffi/cffi
`LICENSE` at tag v2.1.1, read 2026-10-17) is the "MIT No Attribution" licence:
the MIT grant without the attribution condition. It is strictly more permissive
than MIT, so `MIT-0` was added to the allow-list in
`tools/licence_audit.py` rather than recording an exception (an exception cannot
admit an identifier that is off the list). MIT-0 was not on the first allow-list of
check 6; it is on the list now, and it cannot be taken off while cffi is in the runtime
lock, because check 6 would then fail.

## Front-end assets (vendored in `app/static/vendor`)

| Asset | SPDX identifier | LICENSE file read | Date read | Notes |
| --- | --- | --- | --- | --- |
| htmx | 0BSD | bigskysoftware/htmx `LICENSE` | 2026-10-17 | The file is titled "Zero-Clause BSD". |
| Pico CSS | MIT | picocss/pico `LICENSE.md` | 2026-10-17 | |
| Inter | OFL-1.1 | rsms/inter `LICENSE.txt` (the copy in the npm tarball @fontsource-variable/inter 5.3.0, kept as `app/static/vendor/inter/LICENSE`) | 2026-11-13 | The typeface of the interface: two unmodified font files (Latin and Latin Extended, upright, weight and optical-size axes). The SIL Open Font License covers these two font files only, and it is accepted for font files only: it is not on the allow-list of the code audit and no code is under it. The licence allows bundling and redistribution with software and embedding in a document (a report carries the Latin file inside itself); the fonts are not sold on their own and keep their name and licence file. Their `@font-face` rules are in `inter.css`, the project's own file. SHA-256: Latin `2c295d99e26dcf357d4d01bcf270fd6924b600c9a13dd8c363ef114f4c6976fa`, Latin Extended `5e6d4fe9d9f4bff8b2a2469d25ab19576bb85331e22c6ed51398e16f95d56a9c`. |
| three.js 0.186.1 | MIT | mrdoob/three.js `LICENSE` (the copy in the npm tarball three-0.186.1.tgz) | 2026-10-23 | Loaded by the 3D scenes of Home and the client overview and by the Evidence Explorer, from `app/static/vendor/three`, only once a person shows the 3D view and after the browser is found to offer WebGL 2. Two unmodified files of the published build, not committed: `tools/fetch_three.py` writes them in CI and in the image build after checking the tarball integrity (sha512) and the SHA-256 of each file recorded in `app/static/vendor/three/PINNED.json`; `tests/test_evidence_explorer.py` checks them again. The licence file is committed. No CDN. |

## System packages of the image

The image installs these with `apt` from Debian 13, unmodified (`Dockerfile`). They are
programs and libraries beside revrook, not Python packages, so check 6 does not see
them. No code of revrook links to them: the browser is started as a separate program
(`app/reports/pdf.py`).

| Package | Licence | Read in | Date | Notes |
| --- | --- | --- | --- | --- |
| chromium-headless-shell, with chromium-common (156.0.8078.79-1~deb13u1 on the day) | BSD-3-Clause for Chromium itself (`Files: *`). Parts from other projects keep their own terms: the stanzas of the file name Apache-2.0, MIT, MPL-1.1 and MPL-2.0, LGPL-2.0+ and LGPL-2.1+, GPL-2+ (among them files of FFmpeg), ICU, Unicode, zlib and others | Debian's copyright file of the source package `chromium` (metadata.ftp-master.debian.org, 284 KB): the stanza for `Files: *` read, the licence of every other stanza counted, not every stanza read | 2026-11-14 | Prints a report to PDF ([reports.md](reports.md#the-pdf-of-a-report)). The image passes these components on as Debian ships them; their source is Debian's source package. |
| fonts-dejavu-core (2.37-8) | Bitstream Vera licence; the DejaVu changes are in the public domain | Debian's copyright file of the source package `fonts-dejavu` | 2026-11-14 | Draws in a PDF the letters the typeface inside a report does not hold (it holds Latin). Fonts may be passed on with software, not sold on their own. |
| The libraries `apt` installs with the browser (its package dependencies) | **Not read** | | | Unmodified Debian packages. Nothing is recorded about them from memory; each carries its terms in `/usr/share/doc/<package>/copyright` inside the image. |

The base image (`python:3.12-slim`, Debian 13) was already a set of Debian packages
under their own licences before this section existed; it is not recorded here.

## Planned dependencies not yet in `requirements.in`

| Dependency | Needed from | Status |
| --- | --- | --- |
| openpyxl | a possible XLSX import | LICENSE file NOT read. Its source lives on foss.heptapod.net, which could not be read when this list was made. Read it before adding the dependency. |
| httpx | development tests now; possibly runtime later | Direct dependency of the development group only, see the known limit below. LICENSE (BSD-3-Clause) read in encode/httpx `LICENSE.md` on 2026-10-17. |
| hypothesis | property tests (development only) | Not added yet. LICENSE file not read. |
| WeasyPrint, Pango and the other libraries of a PDF library, Noto Sans | not needed | **Not added, not planned and not read.** A PDF is the report printed by the browser of the image (see above and [reports.md](reports.md#the-pdf-of-a-report)), so no PDF library is a dependency. |

## Known limit: httpx pulls in certifi (MPL-2.0)

httpx depends on certifi, whose licence is MPL-2.0. The allow-list permits
MPL-2.0 only for development packages, so httpx cannot be a runtime dependency
under the current policy. httpx is therefore kept in `requirements-dev.in`
(the tests need it) and the runtime lock stays free of certifi. The public DNS
check does not need httpx (dnspython is ISC). httpx can become a runtime dependency
only if the policy allows MPL-2.0 for an unmodified, dynamically used runtime package
with a notice; otherwise another HTTP client is needed. 27.0.0 changes neither.

## Packages not yet read

- Development group (`requirements-dev.in`): pytest, pytest-asyncio, pytest-cov,
  mypy, ruff, pip-tools, certifi, setuptools. Their LICENSE files have not been read. They never enter
  the image, and CI does not audit them: check 6 installs `requirements.txt` only.
  `tools/licence_audit.py --allow-mpl-dev` can audit a development environment by
  hand; no workflow passes that flag.
- Transitive runtime packages: `requirements.txt` is now produced by
  the lock mode of `ci.yml` and the licence audit (check 6) runs in CI on every
  runtime package installed from it, as in `docs/development.md`. A package whose metadata is
  ambiguous fails the audit and is resolved in `licence-exceptions.txt` after its
  LICENSE file is read; the exceptions recorded so far are the ones named in the
  tables above.

## Database driver spike: asyncpg with Alembic

Question: does SQLAlchemy 2 async on asyncpg work with Alembic's async
`env.py`, advisory locks, and the up, check, down, up migration cycle that
CI check 4 runs?

Decision: asyncpg (Apache-2.0, LICENSE file read above) is the driver.
`DATABASE_URL` uses `postgresql+asyncpg://`. pg8000 is the fallback only if the
spike fails, after reading its LICENSE file; it is not adopted.

Evidence: `tests/test_db_spike.py` runs, against PostgreSQL 16, `alembic upgrade
head`, `alembic check`, `alembic downgrade -1`, `alembic upgrade head`, and two
connections competing for the same advisory lock. CI runs the test (check 3, with a
PostgreSQL 16 service container, and check 4 for the migration cycle) and fails if any
test is skipped, so it cannot pass silently without a database. The decision stands on
those checks being green on every merged commit.
