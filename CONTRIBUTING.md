# Contributing

revrook-ce 27.0.0 is the first release of the Community Edition. Contributions are welcome as pull requests, as described below.

## Licence of contributions

By submitting a contribution you agree that it is licensed under the [MIT licence](LICENSE) of this repository.

## Branches and pull requests

- Never commit directly to `development`, `stage` or `main`; open a pull request. The exceptions belong to the release flow: a maintainer fast-forwards `stage` to a release candidate and merges `stage` into `main`, and copies a workflow file from `development` to `main` once its latest change came from a merged pull request ([docs/ci-cd.md](docs/ci-cd.md#the-three-workflows), [known gaps](docs/ci-cd.md#known-gaps)).
- Work on a feature branch named `feat/revrook-ce-<topic>` and open a draft pull request into `development` (or into another feature branch when stacked).
- Commit messages, branch names and pull request titles are public: describe the change in plain words and never use an internal ticket key. Name the branch by its topic, for example `feat/revrook-ce-import-page`.
- Keep one pull request to one reviewable change.
- Mark the pull request ready only when the CI merge gate (`Merge gate summary`) is green and the checklist in the pull request template is complete.
- The author of a pull request does not review it.

## Local checks

The merge gate runs ruff, mypy, pytest with PostgreSQL 16, alembic migration checks, pip-audit, a licence audit, a content licence check, a docker build and a compose smoke test. See [docs/ci-cd.md](docs/ci-cd.md) for the details.

## Documentation

The pages are in `docs/` and indexed in the [README](README.md). `tests/test_docs.py` checks that every link between the pages at the top of the repository and in `docs/` works (not the links in `docs/guides/` or `docs/images/README.md`), that [docs/configuration.md](docs/configuration.md) matches `app/settings.py` and that the README keeps its statements, so a change to a setting or a page comes with its test run. Add a line to the [CHANGELOG](CHANGELOG.md) under Unreleased for a change that a user would notice.

A mapping row to an outside framework is marked verified only by a person who has read its source and added a line to the register in [docs/mapping-verification.md](docs/mapping-verification.md); `python -m app.cli verify-mappings` checks that the two agree.

## Security

Report vulnerabilities privately, see [SECURITY.md](SECURITY.md). Never commit secrets, credentials or real client data.
