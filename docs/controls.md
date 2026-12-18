# The control library and the check engine

`data/controls.yaml` is ruleset PC-RULES v0.1: the 51 controls of the scoring
design, in 8 domains (weights 22, 14, 10, 12, 16, 6, 8, 12, adding up to 100),
with 3 gate controls (PC-ACC-01, PC-ACC-02, PC-BCK-01) and 8 manual-only controls.
The wording, tests, weights and thresholds are our own, uncalibrated design
choices. The library loads and validates the file; the check engine (below) evaluates a control
from stored facts.

## What a control carries

| Key | Meaning |
| --- | --- |
| `id`, `domain`, `title` | `PC-<domain>-<number>`, one of the 8 domain codes, our wording |
| `weight`, `gate` | 3 critical, 2 important, 1 baseline; a gate failure caps the overall score |
| `manual_only`, `artefact` | the control is judged from a dated manual artefact, which is named |
| `max_age_days` | freshness maximum age, `automatic` and `manual`; empty (null) where the scoring design names none |
| `sources` | source codes G, X, R, B, N, D, T, H, M (see the file) |
| `fields` | the fields the rule reads; each is a key of `field_map` or `unavailable` |
| `rule` | `text` is the rule in words, as the ruleset states it; `kind` share or count add exact numbers (`pass`, `partial`); `manual` and `state` are written out in `text` only |
| `automatic_unavailable` | CE cannot compute the automatic measure (licence tier, a permission outside the verified list, no importer): the control is unknown with reason `licence_or_scope`, never pass and never fail |
| `params` | the numbers and words a rule uses besides its `pass` and `partial` thresholds (a window in days, a share, the risky ports); the engine reads each one from here and holds no number of its own, except the `pct` of 100 that PC-EML-03 needs for a pass and the one SPF record and one DMARC record that PC-EML-01 and PC-EML-03 require (any other count fails; `app/checks/email.py`) |
| `manual_alternative` | the check engine accepts a dated manual artefact for an automatic control, at quality 0.9 (in 27.0.0 the application passes no manual evidence to the engine, see below) |
| `mappings` | external framework identifiers, identifiers only, each with `verified: false` |

`field_map` says which importer column carries each field, and `unavailable` lists
the fields no CE importer reads, with the reason. `tests/control_fields.yaml`
must stay equal to the list derived from this file; `tests/test_control_fields.py`
fails on any difference and on an orphan field.

## Validation

`app/checks/controls.schema.json` is a JSON Schema (draft 2020-12) for the file. It
checks every key, type and allowed word, and the rules that follow from a control
being manual-only. `app/checks/library.py` then checks what a schema cannot: control
ids are unique and agree with their domain, domain weights add up to 100, every
field a control reads is declared and read by a control, and a pair of thresholds
is in order. A file that fails is refused with every problem named. The command

```bash
python -m app.cli verify-controls
```

loads the file and the NIST datasets (it needs no database and no keys) and prints
the counts. It exits non-zero unless the library has the numbers of the scoring
design (51 controls, 8 domains whose weights add up to 100, 3 gates and 8
manual-only controls), the check engine has a rule for exactly the controls that
are measured from facts and the file gives each rule exactly the parameters it
reads, and every NIST name has a mapping row and the other way round. The
end-to-end script `scripts/e2e/control_library.sh` runs it inside the image.

## The check engine

`app/checks/engine.py` and the rule modules next to it (`identity.py`, `devices.py`,
`email.py`, `backup.py`, `network.py`, `monitoring.py`) are pure functions. They read
`Evidence` (`app/checks/model.py`): the stored facts of each source, manual evidence
and not-applicable decisions, the exceptions, the vendor lifecycle table and the pack
date as an injected value. They read no database, no clock and no network, so the same
evidence always gives the same results.

**Manual evidence is recorded but not scored in 27.0.0, and no control can be marked
not applicable.** The engine supports manual evidence and not-applicable decisions
(steps 1, 2 and 4 below), but the application passes neither to it: `load_live` of
`app/posture.py` builds the evidence from the imported sources, the open exceptions
and the lifecycle table only. A manual artefact or an attestation can be recorded
through the API and changes no result, and 27.0.0 has no way to mark a control not
applicable, so the 8 manual-only controls and the 7 `automatic_unavailable` controls
always stay Not checked, and a report never reads manual evidence.

Of the 51 controls, 8 are manual-only, 36 are measured from facts by a rule and 7
are `automatic_unavailable` (PC-ACC-06, PC-ACC-07, PC-BCK-02, PC-DEV-06, PC-END-03,
PC-END-05, PC-GOV-06): 43 are evaluated from evidence.

### One result per control

`evaluate_control` returns a status (`pass`, `partial`, `fail`, `unknown`, `na`)
with a reason, the numerator and denominator the rule counted, the evidence quality,
the age of the evidence and whether it is past its maximum age. It decides in this
order:

1. A not-applicable decision with a reason and a named reviewer makes the control
   `na` (27.0.0 has no way to make one). A GATE control needs a second reviewer who is another person; without one
   the decision is refused, a note says why, and the control is evaluated as if it
   had not been made.
2. A manual-only control is judged from its artefact. Without one it is `unknown`
   with the reason `no_artefact`, which in 27.0.0 is always the case in the
   application.
3. An automatic control that CE cannot measure is `unknown` with the reason
   `licence_or_scope`. Otherwise its rule reads the facts. A field that is absent is
   never `pass` and never `fail`: it is `unknown` with `licence_or_scope`. An export
   that holds no row of the kind a rule reads leaves most rules `unknown`: with
   `licence_or_scope`, with `empty_population` (the share rules and some others, such
   as PC-ACC-02) or, for PC-ACC-05, with `no_permanent_assignment`. The exceptions:
   PC-DEV-01 fails (0 of N) when one of its two exports, the device inventory or the
   Intune export, holds no device; PC-GOV-03 fails (0 of N) when the training export
   holds no completion; PC-EML-02 is `unknown` with `lookup_failed` when the DNS check
   holds no domain; PC-DEV-03 and PC-DEV-04 are decided from the device inventory when
   only the Intune export is empty, and PC-LOG-06 from the network export when only the
   device inventory is empty. An empty Conditional Access export leaves PC-ACC-03 and
   PC-ACC-04 `unknown` with `licence_or_scope`: it does not show whether security
   defaults are on. An empty
   population inside an export that does have the field is `unknown` with
   `empty_population` for a share rule, and `pass` for a rule where nothing is wanted
   (no administrator, no shared mailbox, no leaver past the grace period), as the
   scoring design says.
   A value that cannot be told (a flag that is missing, a lookup that failed) in the
   field a rule measures is `unknown` with `unresolved_values` or `lookup_failed` and is
   not read kindly: it cannot lift a failure and cannot complete a pass. These rules
   are exceptions and leave such rows out, so they can pass on the rows that remain:
   - PC-BCK-04 works its share over the assets that are named and whose `immutable`
     flag is given (99 blank and 1 immutable is a pass of 1 of 1);
   - PC-ACC-05 skips an assignment whose `permanent`, `global_admin` or `user` is
     blank, and counts a blank `enabled` as enabled;
   - PC-EML-05 skips an outbound policy whose mode or type is blank, and PC-EML-06 a
     mailbox whose recipient type is blank;
   - PC-GOV-04 never counts a leaver whose leave date is blank as overdue;
   - PC-NET-01 judges a firewall whose end of support is blank by its firmware date
     alone, and PC-NET-04 reads the isolation of a network only when it is marked as a
     guest network;
   - PC-BCK-03 leaves out a restore test whose date is blank, and puts the jobs whose
     asset type is blank in one class, `other`;
   - PC-DEV-03 leaves out a device whose operating system, build or form factor is
     blank, as one the table does not hold.

   Each is `unknown` with `licence_or_scope` only when no row gives the field at all.
   A blank value in a field that chooses which rows a rule counts is read as "not
   counted", and the row is left out: a device whose last seen time is blank is not
   counted as active (PC-DEV-01, 02, 03, 04, 05 and 07, PC-END-01, 02 and 04,
   PC-NET-05, PC-BCK-01 and PC-LOG-06), and a row with a blank device, perimeter
   flag, form factor, operating system or user is left out where that field chooses
   the rows (PC-DEV-01, 03 and 04, PC-BCK-01, PC-NET-01 and 03, PC-LOG-06, PC-END-01
   and PC-GOV-03).
   A share rule (PC-ACC-01, PC-DEV-02, 04, 05 and 07, PC-END-01, 02 and 04,
   PC-NET-05, PC-BCK-01 for a server whose successful job gives no schedule,
   PC-BCK-05, PC-LOG-06) keeps a row whose measured value cannot be told in the
   denominator. It works the share out
   twice, with every row that cannot be told counted as a pass and as a fail, and
   the control has a status only when both ends give the same one; otherwise it is
   `unknown` with `unresolved_values`, as for a count rule. 100 members of whom 99
   have a blank `mfa_capable` are `unknown`, never a pass of 1 of 1. A row that is
   certainly not a pass (a failed backup job, an end-of-support firewall) still fails
   whatever its other values. PC-NET-04 treats a Wi-Fi security mode the importer did
   not recognise (`other`) like a missing one: unknown, not a pass.
4. When the automatic result is `unknown` and the engine is given a manual artefact
   or an attestation for the control, that judgement is used, at the quality of the
   manual evidence. In 27.0.0 the application gives it none, so the result stays
   `unknown`.
5. The open exceptions of the control are attached to the result.

A result is stale when the age of its evidence is past the maximum age of the
control (automatic or manual, from the file). The underlying status is kept; the
scoring engine decays it ([scoring-engine.md](scoring-engine.md)).

### Quality, the 0.9 cap and attestations

`q` is 1 for an automatic export with its capture time, 0.9 for a manual artefact
with its SHA-256, a named reviewer and a date (`manual_alternative_quality`), and
0.6 for an attestation without an artefact (`attestation_quality`); an artefact that
lacks its hash or its reviewer counts as an attestation. `control_score` is `r x q`
with `r` 1 for a pass, one half for a partial and 0 otherwise, so a manual-only
control can earn at most 0.9 of its weight (`contribution`). Both quality factors
are in the control file. They are the engine's rules for manual evidence; in 27.0.0
the application scores no manual evidence, so they apply to nothing it shows.

### The exceptions register

`app/exceptions.py` holds the data structure. An exception names the control, an
owner, a reason (at most 2000 characters), the compensating control (what the client
does instead, optional) and a review date. It is shown beside the result of its
control (`ControlResult.exceptions`) with an overdue flag when its review date is
before the pack date. **It never changes a status, never raises a score and never
counts as evidence**: a failed control with an exception is still a failed control,
and the exception tells the reader that someone accepted it and when to look again.
A closed exception is not passed to the engine. `exception_problems` says what an
entry lacks before it is saved. The register is the page **Exceptions** of each client.

### Vectors

`tests/vectors/<control>.json` holds the vectors of every control that is evaluated
from evidence (43 files, at least 6 vectors each). The 36 files of the controls with
a rule hold the statuses the rule can give at and one step either side of each
threshold, an absent field, a missing source (all but PC-LOG-02) and an empty
population; the 7 files of the `automatic_unavailable` controls hold 6 vectors that
all expect `unknown`. They are written by `tools/make_vectors.py` from `data/controls.yaml`:
the expected share or count is worked out from the thresholds of the file with exact
fractions, not by the engine, and a rule written out in words has its expected
result written by hand from the rule text. `tests/test_check_vectors.py` runs the
engine on every vector and fails when a stored file differs from what the generator
writes now, so a changed threshold cannot leave a stale vector behind. To regenerate
after a deliberate change of the control file:

```bash
python3 tools/make_vectors.py
```

### Nothing external is rendered while it is unverified

`app/checks/render.py` is the one place that prints a control with its external
identifiers for a reader; `revrook verify-mappings --list` also prints each unverified
row (control, framework, identifier) for the person who checks them
(`app/checks/mappings.py`, `app/cli.py`). In 27.0.0 only the tests call `render.py`: no report or page prints an external
identifier, and a report prints the title and label of a control through
`app/reports/view.py` and its templates. It takes the external identifiers from `app.checks.library.visible_mappings` and prints only
the rows a person marked `verified: true`, with the NIST name and credit for those
rows. A row that is still `verified: false` never reaches the output: not its
identifier, not its framework label, not its NIST name or credit. A test renders all
51 controls and looks for all of them.

## External frameworks

CIS Controls, ISO 27001, Cyber Essentials, NIS2 and the NIST identifiers are
navigation aids to our own wording. Nothing from CIS, the Secure Controls Framework,
ISO text, the CSA CCM or SIG is embedded. Every mapping row ships `verified: false`
(`uncertain: true` marks a mapping the scoring design itself calls uncertain). A report prints an external
identifier only for a row a person has verified, and must take its identifiers from
`app.checks.library.visible_mappings`.

NIST CSF 2.0 and NIST SP 800-171 Rev 3 names come from the NIST OSCAL content
repository (public domain, and CC0 1.0): `data/nist/nist-csf-2.0-names.json` and
`data/nist/nist-sp800-171r3-names.json`, each with its credit, source file, commit
and licence, and a row in `LICENSES-CONTENT.md`. Only the identifiers the file maps
to are included. A NIST name is shown only for a verified row, with the credit of
its dataset (`app.checks.render.credit_lines`); `app.checks.reference.credit_lines`
returns the credit of every loaded dataset, verified or not.

## Known limits of the library

- Where the scoring design names one freshness age for an automatic control, it does
  not name the manual age; the file leaves that age empty.
- `PC-ACC-07` and `PC-BCK-02` are marked `automatic_unavailable` because their
  measure needs a field no CE importer reads (guest sign-in activity and the
  invitation setting; the licensed mailbox and site counts).
- `PC-END-03` needs `R.threats` and `PC-END-05` needs `R.installed_software`; no
  importer yields them and none was invented. Both are unknown with
  `licence_or_scope`. The reason on the *field* `R.installed_software` is
  `shipped_list` (it would be compared with a table we ship) while the reason on the
  *control* is `licence_or_scope` (no importer): the two describe different things,
  and the scoring design names neither word.
- `PC-BCK-01` (a GATE) lists the licensed mailboxes `G.licensedMailboxes` among its
  fields, which no CE importer reads, and is not flagged unavailable. The engine
  reads the servers of the RMM inventory as the in-scope assets and leaves mailboxes
  out; the GATE can therefore pass without any mailbox being backed up, although the
  scoring design names "in-scope assets from R servers and G licensed mailboxes".
- `PC-LOG-02` reads no import field: it reads our own versioned log-retention table
  (passed to the engine as `licence_log_retention_days`) and a manual artefact. That
  table does not exist yet; without it and without an artefact the control is
  unknown.
- `PC-DEV-03` joins devices to the vendor end-of-support table shipped in
  `data/lifecycle.yaml` (`app/checks/lifecycle.py`, given to the engine as
  `Evidence.lifecycle`): Windows client and server builds and Ubuntu LTS releases,
  with the vendors' dates and links. A device matches the longest version prefix of
  its family; where one build is two products (10.0.26100 is Windows 11 24H2 and
  Windows Server 2025) the entry names a form factor, and a device of unknown form
  factor matches neither. Windows client dates are the Home and Pro ones; Enterprise,
  Education and paid Extended Security Updates are recorded as exceptions. macOS,
  Debian and Red Hat are not in the table (no dates, or version numbers that would
  match each other), so their devices count as not in the table.
- PC-EML-01 to 03 read the facts of our own DNS check, in the shape
  documented in `app/checks/email.py`. A client that has never been checked has
  these three controls unknown with `licence_or_scope`. The check stores its result as
  evidence of the source `dns-check` (`app/dns_service.py`); a lookup that timed out
  or failed is stored as `lookup_failed` with its reason and the controls are then
  unknown with `lookup_failed`, never a fail. See `docs/dns-check.md`.

## Known gaps

- The check engine itself does not check `Evidence.as_of`: a naive one (no time
  zone) raises `TypeError` when it is compared with a capture time, which is always
  timezone aware. The scoring entry point (`score_evidence` of
  `app/scoring/engine.py`) refuses a naive `as_of` with a `ValueError` before any
  control is evaluated, and the application always passes an aware one.
- The reason and the reviewers of a not-applicable decision (`NaReview`) have no
  length limit in the engine, and the reason is copied into `result.detail`. The report
  escapes it when it renders HTML (Jinja2 autoescape; `tests/test_reports.py` prints a
  hostile reason and finds it as text), and its completeness check refuses a reason or
  a reviewer longer than 2000 characters before a report is exported; the second
  reviewer is not length-checked. 27.0.0 has no way to make a not-applicable decision,
  so none reaches the engine or a report.
- A firewall rule source such as `0.0.0.0/0 - LAN` (an address and a name around a
  spaced dash) is read as one word and is unknown. This is not fail-open: an unknown
  source never counts as restricted.
