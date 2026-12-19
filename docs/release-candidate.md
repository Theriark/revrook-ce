# Release candidate

> **27.0.0, the first release.** The repository has three workflows: `CI`,
> `Promote - Stage` and `Release` ([ci-cd.md](ci-cd.md)). `Promote - Stage` tags each
> candidate `v27.0.0-rc.N` and deploys it to Stage; once Stage has been checked, a
> maintainer runs `Release`, which releases the candidate Stage runs as `v27.0.0`,
> without rebuilding it. No workflow moves `stage` or `main`: they are moved outside
> the workflows (the `lock` job of `CI` pushes only to the branch it is dispatched on).
> The updates below are the history of the earlier candidates and name the workflows
> of their time.

What the release workflows do and how the first release is made. The updates below
are dated history: each records what was read on its day.

## Update of 2026-10-28 (application build `2e6b540e`, documented and captured from `ab870e4d`)

Read on 2026-10-27 and 2026-10-28 from the deployment record of the Development
site, before and after each of the three capture sessions of the screenshots of
the [guides](guides/README.md); each pair of reads gave the same facts. Later
documentation-only commits are deployed on top with the same application code; the
deployed head is read from the revision label of the running image.

| Fact | Value |
| --- | --- |
| Application build documented and captured | application build `2e6b540ecde7561141b897e3be471ba311e53e04` (merge of pull request #86), which adds one style rule (the links of a chosen client row let its tint through) to commit `f6fc70857e776629e13edb04e75a353bee6682fe` (merge of pull request #84, image `sha256:49ab77bf0718d3ee37cb477da54a1a1fd5ea9d2ceedd51fc406f952351e6045a`, deployed 2026-10-27T04:41:02Z), which adds style rules only to commit `d0a2e9fe8c769bb3fdb8ee884a3c16199dcc57a5` (merge of pull request #83, image `sha256:91c6b72cb44ddd4aba33b1c04c0b2b27283311ebab5f752eba92faa5b67183ef`, deployed 2026-10-26T14:27:34Z). The pictures were captured from the deployment of documentation commit `ab870e4dd8af940747344544be459f84d773227e` (merge of pull request #87 on that application build; it changes documentation only, so it runs the same application code), image `ghcr.io/theriark/revrook-ce@sha256:2b49e1635a8ebaccd629c65be3bf0ebc59ac20b9b954844626a178379deedf1b`, deployed 2026-10-28T10:37:26Z on the Development site, the revision label of the image checked against the commit |
| Screenshot capture source | 45 pictures taken on `d0a2e9fe` on 2026-10-27 between 01:56 and 02:32 Europe/Lisbon (UTC+00:00, so the same as UTC); 5 that showed a layout finding fixed by pull request #84 taken again on `f6fc7085` between 04:53 and 05:02; the 4 that show chosen rows taken again on `ab870e4d` on 2026-10-28 between 10:51 and 10:53; the 2 of the sign-in page kept after a byte-for-byte comparison with a fresh capture ([capture manifest](images/README.md)) |
| Release candidate tags | `v27.0.0-rc.1` (commit `3d9c598e`), `v27.0.0-rc.2` (commit `742c2663`), `v27.0.0-rc.3` (commit `bf22681a`) and `v27.0.0-rc.4` (commit `8aa84591`) existed as annotated tags made by the `prepare-rc` job, the candidate job of that time; none named this candidate. Its tag was to be made by that job, not by this page |

## Update of 2026-10-25 (application build documented and captured, `b4634182`)

Read on 2026-10-25 from the deployment record of the Development site, before
and after the screenshots of the [guides](guides/README.md) were captured again; both
reads gave the same facts. Later documentation-only commits are deployed on top with the
same application code; the deployed head is read from the revision label of the running
image.

| Fact | Value |
| --- | --- |
| Application build documented and captured | commit `b4634182e0fd68d760c209fcc6051ff9adceea2e` (merge of pull request #74), image `ghcr.io/theriark/revrook-ce@sha256:cfcb12a8a3979bc10957ca220c59e26b28bbc7742669b868373a7451192ea7d5`, deployed 2026-10-25T10:45:58Z on the Development site, the revision label of the image checked against the commit |
| Screenshot capture source | the same commit and image: 53 pictures taken on 2026-10-25 between 11:03 and 11:43 Europe/Lisbon (UTC+00:00 after that morning's clock change, so the same as UTC), after that deployment and before any later one; the 2 of the sign-in page kept after a byte-for-byte comparison with a fresh capture; 1 picture of the profile editor kept from the set of 2026-10-24 and marked so ([capture manifest](images/README.md)) |
| Release candidate tags | `v27.0.0-rc.1` (commit `3d9c598e`), `v27.0.0-rc.2` (commit `742c2663`) and `v27.0.0-rc.3` (commit `bf22681a`) existed as annotated tags made by the `prepare-rc` job, the candidate job of that time; none named this candidate. Its tag was to be made by that job, not by this page |

## Update of 2026-10-24 (application build documented and captured, `314d239c`)

This section is history: the candidate of 2026-10-24.

Read on 2026-10-24 from the deployment record of the Development site, before
and after the screenshots of the [guides](guides/README.md) were captured again; both
reads gave the same facts. Later documentation-only commits are deployed on top with the
same application code; the deployed head is read from the revision label of the running
image.

| Fact | Value |
| --- | --- |
| Application build documented and captured | commit `314d239c38965e5ea503ba6526c62d0d2ea7b523` (merge of pull request #62), image `ghcr.io/theriark/revrook-ce@sha256:30bf7d9727764d91b490a73d7b621d4284fc18397ac140e648290c4336581ca6`, deployed 2026-10-24T09:11:03Z on the Development site, the revision label of the image checked against the commit |
| Screenshot capture source | the same commit and image: all 44 pictures were taken on 2026-10-24 between 11:01 and 11:10 Europe/Lisbon (10:01 to 10:10 UTC), after that deployment and before any later one ([capture manifest](images/README.md)) |
| Release candidate tags | `v27.0.0-rc.1` (commit `3d9c598e`) and `v27.0.0-rc.2` (commit `742c2663`) existed as annotated tags made by the `prepare-rc` job, the candidate job of that time; neither named this candidate. Its tag was to be made by that job, not by this page |

Everything below this section is kept as it was written, as the history of earlier
readings.

## Update of 2026-10-21 (read against commit `c41125fd`)

This section is history: it describes the candidate of 2026-10-21 and the state of the
tags on that day.

Read again on 2026-10-21 against commit `c41125fd4d2676e7bbed7e1bc5aee14c39c8bdac`,
the head of `development` at the time of that reading. Two sets of facts from that day
are recorded here and must not be confused:

| Fact | Commit | Image digest | How it was read |
| --- | --- | --- | --- |
| Capture-time facts (this reading, the screenshots of the [guides](guides/README.md) and their [capture manifest](images/README.md)) | `c41125fd4d2676e7bbed7e1bc5aee14c39c8bdac` | `sha256:d7be83099de1fd230c5997461b28e785348d69b57fe24dce710df268c9a13333` | the pages of the Development site linked the stylesheets with the version query of this commit; the digest is the one the registry returned for the tag `sha-c41125fd...` on that day. Four pictures (Settings, the preview page and the two of the rendered review) were captured again between 20:31 and 20:33 Europe/Lisbon while the deployed candidate below was running; the manifest marks them with its commit and digest |
| Deployed Development candidate (later the same day) | `f143e3db58fced1d8c993fe891174a8bb6f12873` | `sha256:b5d6faed26e29c9137851f6fcbc45aa892a96788baec97ceebb7527dd923e2a0` | the deployment record of the Development site (deployed 2026-10-21T12:55:26Z); re-read on 2026-10-21 |

The capture-time commit and digest are what the site ran when the pictures were taken.
The deployed candidate is a later `development` commit with its own image; the two are
different identities and no match between them is claimed. The documentation commits
merged after the candidate had no CI push run and no image of their own in the
deployment record (observed; the cause is not verified here), so nothing was
redeployed for them. The commit and the digest of the first release candidate were to
be fixed only when the release candidate step ran, and read then, not from this page.
The points below are those of 2026-10-21, kept as they were then; what had changed
since the first reading:

- Development is deployed automatically after every merge into `development` that
  changes the application ([ci-cd.md](ci-cd.md)); on that day the pages of the live
  site linked the stylesheets with the version query of the commit they ran.
- The release path then had a release candidate step, on `development`: after the
  Development checks and the complete documentation set
  ([release-notes.md](release-notes.md), the [guides](guides/README.md) and the capture
  manifest of the screenshots), the `prepare-rc` job of `ci.yml` was to create an
  annotated tag `v27.<minor>.<patch>-rc.<n>` and a GitHub prerelease for the exact
  tested commit and image, without deploying Stage or publishing a stable version;
  `promote-stage.yml` was to take that tag and `finalize-release.yml` to turn it into
  the stable tag. On 2026-10-21 no such tag existed in the repository and none of
  these three workflows had run. Stage promotion and the stable release were separate
  decisions, each its own maintainer dispatch. The `prepare-rc` job and
  `finalize-release.yml` are gone since: `Promote - Stage` tags the candidates and
  `Release` releases them ([ci-cd.md](ci-cd.md)).
- The known limits of that candidate were 321 unverified mapping rows, no importer for
  `PC-END-03` and `PC-END-05`, no PDF export, the open copyright holder name of the
  MIT licence, and the open branch protection. Several of them no longer hold; the
  limits of 27.0.0 are in [release-notes.md](release-notes.md#known-limits).

## Status

- 27.0.0 is the first release. `pyproject.toml` and `app/__init__.py` both say `27.0.0`,
  and `tests/test_packages.py` pins both.
- Development and Stage run the same candidate. Stage is checked by hand, and
  a maintainer releases it after that ([ci-cd.md](ci-cd.md)).
- There is no Production deployment for the Community Edition: the release is the
  stable tag, the image tag and the GitHub Release.

## Checks of the first release

| # | Check | State | Where to see it |
| --- | --- | --- | --- |
| 1 | A new user follows the quick start and exports a demo quarterly review in under ten minutes | Run by the compose smoke test (check 9 of `CI`: on a pull request labelled `ci-go`, on a merge into `development` and on a `ci` dispatch) through `tests/e2e/run.sh`; it fails at ten minutes, and the log of the run prints the seconds | [quick-start.md](quick-start.md), `scripts/e2e/quick_start.sh` |
| 2 | No open high or medium security finding | The findings table of the review lists every finding; every finding of Medium severity is fixed and the accepted ones are Low or Info | [security-review.md](security-review.md) |
| 3 | The extension API is documented and frozen | Documented as version 1, with contract tests for every extension point | [extension-api.md](extension-api.md), `tests/test_extension_api.py` |
| 4 | The same image digest runs on Development and on Stage | `Promote - Stage` deploys the digest Development runs to Stage without a rebuild and tags it as the candidate; `Release` releases that digest | [ci-cd.md](ci-cd.md) |
| 5 | The README states that scores are uncalibrated, that mappings are unverified unless marked and that nothing is a certification | Done; `tests/test_docs.py` fails if a statement is removed | [README](../README.md) |

An upgrade test from the previous tag needs a previous release. 27.0.0 is the first
release, so there is no earlier release to upgrade from: `tests/test_upgrade.py`
upgrades a database from each earlier schema revision instead
([upgrade.md](upgrade.md)), and a test from `v27.0.0` starts with the next release.

## Mapping verification

There are 321 mapping rows and none is verified, so no report prints an outside
identifier. `python -m app.cli verify-mappings` shows the state, and checks every NIST
identifier against the pinned names extract. That is a consistency check, not a
comparison with the full NIST catalog: the extract holds the 32 CSF and 26 SP 800-171
identifiers that the control file maps, transcribed from the catalog at the recorded
commit, and its fidelity to the catalog is not re-checked here. CIS, ISO/IEC 27001,
Cyber Essentials and NIS2 have no pinned source and need a person to read the
publisher's page ([mapping-verification.md](mapping-verification.md)). The design says the
maintainers mark the rows they confirmed. The command and the register exist and no row
is marked, because a row is marked by someone who has read the source against the
control. 27.0.0 is released with every row unverified; `verify-mappings --strict` is
the check for a later release that wants verified rows.

## Release workflows

The workflows that an earlier check of this page read (the `prepare-rc` job,
`finalize-release.yml` and `promote-production.yml`) were replaced on 2026-11-11 and
2026-11-17 by `Promote - Stage` and `Release` ([ci-cd.md](ci-cd.md)). `Release` reads
what Stage runs, refuses a digest that is not the image of the `stage` head, and writes
the GHCR tag, the annotated stable tag and the GitHub Release; it moves no branch.
Because it does not rebuild, the version is set in the source before the final
candidate.

## How the first release is made

1. The documentation, the guides and their pictures describe the application that
   Development runs.
2. The version is `27.0.0` in `pyproject.toml` and `app/__init__.py`, and the
   Unreleased section of the [CHANGELOG](../CHANGELOG.md) became `[27.0.0]`, dated
   2026-12-11, the day it was last re-dated (it was first made on 2026-11-27); changes
   made after that day up to the release are in the same entry.
3. A maintainer dispatches `Promote - Stage`, which tags the candidate and deploys it
   to Stage; `stage` is fast-forwarded to the candidate tag outside the workflow, and
   Stage is checked by hand.
4. A maintainer merges `stage` into `main`, outside the workflows, and dispatches
   `Release`, which creates the tag `v27.0.0` on the candidate Stage runs.
5. Open after the release: the mapping rows stay unverified
   ([mapping-verification.md](mapping-verification.md)) and branch protection is a human
   action that has not been done.
