"""Contract tests of the delivery workflows (release standard, one button each).

The repository has three workflows: CI, Promote - Stage and Release. The promotion to
stage dispatches promote-stage.yml and the release dispatches release.yml, both on
development with no required input: each takes only the optional boolean dry_run. No
workflow moves the stage or main branch: that is done outside the workflows with a
token that may push branches. The tests read the workflow files and run the release
tag script on throwaway git repositories; nothing is dispatched and nothing needs a
network.
"""

import json
import os
import re
import subprocess
from pathlib import Path
from typing import Any

import pytest
import yaml

# The Development domain, built from parts so the file does not spell it.
INTERNAL_DOMAIN = "theriark" + ".dev"

ROOT = Path(__file__).resolve().parent.parent
WORKFLOWS = ROOT / ".github" / "workflows"
TAGS_SCRIPT = ROOT / ".github" / "scripts" / "release_tags.sh"
GROUP = "revrook-ce-delivery"
DEVELOPMENT_JOB = "Deploy Development (build once, deploy the digest)"
ONE_BUTTON = ("promote-stage.yml", "release.yml")
# The shape a one-button workflow must have before it is dispatched.
DISPATCH_BLOCK = re.compile(
    r"workflow_dispatch:\s*\n([\s\S]*?)(?:\n\S|\n  [a-z_]+:\s*\n(?!\s{4}))"
)
# Anything that creates a tag, an image tag, a release, a deployment or a ref.
WRITES = (
    "--method POST",
    "--method PATCH",
    "imagetools create",
    "gh release create",
    "dokploy-deploy",
)
DIGEST_A = "sha256:" + "a" * 64
DIGEST_B = "sha256:" + "b" * 64


def load(name: str) -> dict[str, Any]:
    document = yaml.safe_load((WORKFLOWS / name).read_text(encoding="utf-8"))
    # YAML 1.1 reads the key `on` as the boolean True.
    document["on"] = document.pop(True, document.get("on"))
    return document  # type: ignore[no-any-return]


def text(name: str) -> str:
    return (WORKFLOWS / name).read_text(encoding="utf-8")


def run_blocks(name: str) -> list[str]:
    blocks = []
    for job in load(name)["jobs"].values():
        blocks.extend(step["run"] for step in job["steps"] if "run" in step)
    return blocks


def step_source(step: dict[str, Any]) -> str:
    return str(step.get("run", "")) + str(step.get("uses", ""))


def test_the_workflow_set_is_ci_stage_and_release() -> None:
    names = sorted(path.name for path in WORKFLOWS.glob("*.yml"))
    assert names == ["ci.yml", "promote-stage.yml", "release.yml"]
    assert load("ci.yml")["name"] == "CI"
    assert load("promote-stage.yml")["name"] == "Promote - Stage"
    assert load("release.yml")["name"] == "Release"


@pytest.mark.parametrize("name", ONE_BUTTON)
def test_one_button_has_only_an_optional_dry_run(name: str) -> None:
    triggers = load(name)["on"]
    assert set(triggers) == {"workflow_dispatch"}
    declared = triggers["workflow_dispatch"]["inputs"]
    assert set(declared) == {"dry_run"}
    assert declared["dry_run"]["type"] == "boolean"
    assert declared["dry_run"]["required"] is False
    assert declared["dry_run"]["default"] is False
    block = DISPATCH_BLOCK.search(text(name))
    assert block is not None
    assert not re.search(r"required:\s*true", block.group(1))


@pytest.mark.parametrize("name", sorted(path.name for path in WORKFLOWS.glob("*.yml")))
def test_every_deployment_run_shares_one_group_that_is_never_cancelled(
    name: str,
) -> None:
    concurrency = load(name)["concurrency"]
    if name == "ci.yml":
        # Pull request runs get their own cancellable group; every other event
        # shares the delivery group.
        expected = "${{ github.event_name == 'pull_request' }}"
        assert GROUP in concurrency["group"]
        assert concurrency["cancel-in-progress"] == expected
    else:
        assert concurrency == {"group": GROUP, "cancel-in-progress": False}


@pytest.mark.parametrize("name", sorted(path.name for path in WORKFLOWS.glob("*.yml")))
def test_no_workflow_deploys_production_or_writes_development(name: str) -> None:
    source = text(name)
    environments = {job.get("environment") for job in load(name)["jobs"].values()}
    assert "production" not in environments
    assert "git/refs/heads/development" not in source
    assert "force=true" not in source


@pytest.mark.parametrize("name", ONE_BUTTON)
def test_the_buttons_never_move_stage_or_main(name: str) -> None:
    # The Actions token may not move a branch to a commit that changes workflow
    # files; stage and main are moved outside the workflows, with a token that may
    # push branches.
    source = text(name)
    assert "git/refs/heads/" not in source
    assert "--method PATCH" not in source
    assert "/merges" not in source
    assert not re.search(r"\bgit\s+push\b", source)
    # No guard refuses a run because a branch move would cross workflow files.
    assert "-- .github/workflows" not in source
    assert "GITHUB_TOKEN cannot" not in source
    # refs/heads/stage and refs/heads/main appear only as fetch sources.
    rest = re.sub(r"\+refs/heads/(stage|main):refs/remotes/origin/\1", "", source)
    assert "refs/heads/stage" not in rest
    assert "refs/heads/main" not in rest
    assert not re.search(r"heads/(stage|main)\b[^\n]*(-f sha=|--method)", source)


def test_ci_never_touches_stage_or_main() -> None:
    source = text("ci.yml")
    assert "heads/main" not in source
    assert "git/refs/heads/stage" not in source


@pytest.mark.parametrize("name", ONE_BUTTON)
def test_nothing_is_rebuilt(name: str) -> None:
    source = text(name)
    assert "build-push-action" not in source
    assert ":latest" not in source
    assert not re.search(r"docker\s+(buildx\s+)?build\b", source)


@pytest.mark.parametrize("name", ONE_BUTTON)
def test_inputs_reach_scripts_only_through_environment_variables(name: str) -> None:
    for block in run_blocks(name):
        assert "${{" not in block


@pytest.mark.parametrize("name", ONE_BUTTON)
def test_only_development_runs_the_button(name: str) -> None:
    source = text(name)
    assert '[[ "${GITHUB_REF}" == "refs/heads/development" ]]' in source
    # Only the literal true or false is accepted as dry_run.
    assert 'case "${DRY_RUN_INPUT}" in' in source
    assert "DRY_RUN_INPUT: ${{ inputs.dry_run }}" in source


def test_promote_writes_only_after_the_tests_and_never_in_a_dry_run() -> None:
    jobs = load("promote-stage.yml")["jobs"]
    assert set(jobs) == {"plan", "test", "coverage", "promote"}
    promote = jobs["promote"]
    assert promote["if"] == "needs.plan.outputs.dry_run == 'false'"
    assert promote["needs"] == ["plan", "test", "coverage"]
    assert promote["environment"] == "stage"
    for job_id in ("plan", "test", "coverage"):
        for step in jobs[job_id]["steps"]:
            assert not any(write in step_source(step) for write in WRITES), job_id
    first = promote["steps"][1]
    assert first["name"] == "Refuse to write in a dry run and re-check the plan"
    assert '[[ "${DRY_RUN}" == "false" ]]' in first["run"]
    # The suite runs on the commit Development runs, not on the development head.
    for job_id in ("test", "coverage"):
        checkout = jobs[job_id]["steps"][0]
        assert checkout["with"]["ref"] == "${{ needs.plan.outputs.commit }}"
    assert "pytest -q --cov=app" in text("promote-stage.yml")
    assert jobs["test"]["strategy"]["matrix"]["shard"] == [1, 2, 3, 4]


def test_promote_writes_in_the_standard_order() -> None:
    source = text("promote-stage.yml")
    assert "bash .github/scripts/release_tags.sh next" in source
    assert (
        source.index("Create or reuse the annotated release candidate tag")
        < source.index("Tag the immutable image as the candidate version")
        < source.index("uses: ./.github/actions/dokploy-deploy")
        < source.index("Verify Stage health, digest and revision")
        < source.index("Tag the promoted image as stage")
    )


def test_promote_checks_read_only_that_stage_can_fast_forward() -> None:
    jobs = load("promote-stage.yml")["jobs"]
    plan = {step.get("name"): step for step in jobs["plan"]["steps"]}
    check = plan["Check that stage can fast-forward to the commit"]["run"]
    assert 'git merge-base --is-ancestor "${stage_sha}" "${COMMIT}"' in check
    assert "is not an ancestor of the commit Development runs" in check
    assert not any(write in check for write in WRITES)
    # Checked again before the first write of the promote job.
    refuse = jobs["promote"]["steps"][1]["run"]
    assert (
        'git merge-base --is-ancestor refs/remotes/origin/stage "${SOURCE_SHA}"'
        in refuse
    )


def test_promote_prints_the_candidate_and_commit() -> None:
    source = text("promote-stage.yml")
    # The plan summary and the result summary both name the tag and its commit.
    line = "fast-forward stage to candidate \\`${RC_TAG}\\` = commit \\`"
    assert line + "${COMMIT}\\`" in source
    assert line + "${SOURCE_SHA}\\`" in source


def test_promote_deploys_the_registered_stage_application() -> None:
    source = text("promote-stage.yml")
    assert "title: Stage ${{ env.SOURCE_SHA }}" in source
    # The targets are repository secrets, never values in the public file.
    assert "STAGE_APPLICATION_ID: ${{ secrets.DOKPLOY_APP_ID_STAGE }}" in source
    assert "STAGE_HOST: ${{ secrets.STAGE_HOST }}" in source
    assert "DEV_APPLICATION_ID: ${{ secrets.DOKPLOY_APP_ID_DEV }}" in source
    assert "DEV_HOST: ${{ secrets.DEV_HOST }}" in source
    assert DEVELOPMENT_JOB in source
    action = (ROOT / ".github/actions/dokploy-deploy/action.yml").read_text("utf-8")
    assert "revrook-ce GitHub Actions run ${GITHUB_RUN_ID}" in action


def test_workflows_name_no_internal_host_or_application_id() -> None:
    # The public files reference the Dokploy targets by secret name only.
    for name in ("ci.yml", "promote-stage.yml", "release.yml"):
        source = text(name)
        assert INTERNAL_DOMAIN not in source
        assert "vars.DEV_HOST" not in source and "vars.STAGE_HOST" not in source
        assert "vars.DOKPLOY_APP_ID" not in source
        assert not re.search(r"APPLICATION_ID: (?!\$\{\{ secrets\.)", source)
        assert not re.search(r"_HOST: (?!\$\{\{ secrets\.)", source)


# Words of a private approval process; "merge gate" (the CI summary check) is plain.
INTERNAL_PROCESS = re.compile(
    r"gate script|operator|broker|\bcrew\b|\bphase\b|gate [0-9]|"
    r"the gate (?:merge|fast|can|could)|for the gate|release standard",
    re.IGNORECASE,
)


def test_public_delivery_files_name_no_internal_process() -> None:
    files = sorted(
        path
        for path in (ROOT / ".github").rglob("*")
        if path.is_file() and path.suffix in {".yml", ".yaml", ".sh", ".md"}
    )
    assert any(path.name == "release.yml" for path in files)
    for path in files:
        found = INTERNAL_PROCESS.findall(path.read_text(encoding="utf-8"))
        assert not found, f"{path.relative_to(ROOT)}: {found}"


# The documents that describe the delivery workflows also use plain words: a
# maintainer dispatches each button, no approval step or manual QA stage is named.
DELIVERY_DOCS = (
    "docs/ci-cd.md",
    "docs/release-candidate.md",
    "docs/release-notes.md",
    "CHANGELOG.md",
)
DELIVERY_PROCESS = re.compile(
    INTERNAL_PROCESS.pattern + r"|\bapprov|human QA|the gate\b(?! (?:cap|control))",
    re.IGNORECASE,
)


@pytest.mark.parametrize("name", DELIVERY_DOCS)
def test_delivery_docs_name_no_internal_process(name: str) -> None:
    source = (ROOT / name).read_text(encoding="utf-8")
    # Brand files are "approved" assets in the changelog; that is not a process step.
    source = source.replace("approved mark", "")
    found = DELIVERY_PROCESS.findall(source)
    assert not found, f"{name}: {found}"
    if name == "docs/ci-cd.md":
        assert "A maintainer dispatches `promote-stage.yml`" in source
        assert "dispatches `release.yml` once Stage has been checked" in source


def test_release_refusal_names_a_maintainer_merge() -> None:
    source = text("release.yml")
    assert (
        "A maintainer merges stage into main before a real run; "
        "this workflow never moves main." in source
    )


def test_development_summary_names_how_stage_finds_the_commit() -> None:
    source = text("ci.yml")
    assert "source_sha above" not in source
    assert "earlier approved digest" not in source
    assert "org.opencontainers.image.revision label (/healthz reports no revision)" in (
        source
    )


def test_the_development_image_carries_version_source_and_revision() -> None:
    steps = load("ci.yml")["jobs"]["deploy-development"]["steps"]
    build = next(step for step in steps if step.get("id") == "build")
    labels = dict(
        line.split("=", 1) for line in build["with"]["labels"].strip().splitlines()
    )
    source = "https://github.com/${{ github.repository }}"
    assert labels == {
        "org.opencontainers.image.source": source,
        "org.opencontainers.image.revision": "${{ github.sha }}",
        "org.opencontainers.image.version": "${{ steps.version.outputs.version }}",
    }
    version = next(step for step in steps if step.get("id") == "version")
    assert steps.index(version) < steps.index(build)
    assert '["project"]["version"]' in version["run"]


# A target value, or a URL built from one, in a printed line.
TARGET_VALUE = re.compile(
    r"\$\{\{? ?(?:env\.)?(?:DEV_HOST|STAGE_HOST|DEV_APPLICATION_ID|"
    r"STAGE_APPLICATION_ID|APP_ID|EXPECTED_HOST|HEALTH_URL)\b"
)
PRINTS = re.compile(r"\becho\b|::(?:error|warning|notice)::|\bfail \"|\bprintf\b")


def test_no_log_or_summary_line_prints_a_target_host_or_id() -> None:
    # Secrets are masked in the logs, but the summaries and messages name the
    # Development or Stage site instead of printing the host, URL or app id.
    names = ("ci.yml", "promote-stage.yml", "release.yml")
    files = [WORKFLOWS / name for name in names]
    files.append(ROOT / ".github/actions/dokploy-deploy/action.yml")
    for path in files:
        for number, line in enumerate(path.read_text("utf-8").splitlines(), 1):
            if PRINTS.search(line):
                assert not TARGET_VALUE.search(line), f"{path.name}:{number}: {line}"
    assert 'echo "- Site: the Development site"' in text("ci.yml")
    deploy = load("ci.yml")["jobs"]["deploy-development"]["steps"][0]
    assert deploy["name"] == "Require the Development target secrets"
    promote = text("promote-stage.yml")
    assert 'echo "- Site: the Stage site"' in promote
    assert "on the Stage site (health, digest and revision verified)" in promote
    for name in ("promote-stage.yml", "release.yml"):
        # The health checks keep curl quiet so no URL reaches the log.
        for line in text(name).splitlines():
            if "curl" in line and "/healthz" in line:
                assert "--show-error" not in line and ">/dev/null 2>&1 ||" in line


def test_release_publishes_in_the_standard_order() -> None:
    steps = load("release.yml")["jobs"]["release"]["steps"]
    names = [step.get("name") for step in steps]
    assert (
        names.index("Refuse to write in a dry run and re-check stage")
        < names.index("Tag the image with the version")
        < names.index("Create the annotated stable tag")
        < names.index("Create the GitHub Release")
    )


def test_every_release_write_is_skipped_in_a_dry_run() -> None:
    job = load("release.yml")["jobs"]["release"]
    guard = "steps.mode.outputs.dry_run == 'false'"
    writers = [
        step for step in job["steps"] if any(w in step_source(step) for w in WRITES)
    ]
    assert [step["name"] for step in writers] == [
        "Tag the image with the version",
        "Create the annotated stable tag",
        "Create the GitHub Release",
    ]
    for step in writers:
        assert str(step.get("if", "")).startswith(guard), step["name"]
    names = [step.get("name") for step in job["steps"]]
    refuse = names.index("Refuse to write in a dry run and re-check stage")
    assert all(names.index(step["name"]) > refuse for step in writers)
    assert '[[ "${DRY_RUN}" == "false" ]]' in job["steps"][refuse]["run"]


def test_release_reads_what_stage_runs_and_never_deploys() -> None:
    source = text("release.yml")
    assert "dokploy-deploy" not in source
    assert "application.update" not in source
    assert "application.deploy" not in source
    assert "STAGE_APPLICATION_ID: ${{ secrets.DOKPLOY_APP_ID_STAGE }}" in source
    assert "+refs/heads/stage:refs/remotes/origin/stage" in source
    assert "bash .github/scripts/release_tags.sh current" in source
    assert "--verify-tag" in source
    assert "--prerelease" not in source
    assert load("release.yml")["jobs"]["release"]["environment"] == "stage"


def test_a_real_release_refuses_before_any_write_when_main_lacks_stage() -> None:
    steps = load("release.yml")["jobs"]["release"]["steps"]
    names = [step.get("name") for step in steps]
    read = steps[names.index("Read what Stage runs")]
    assert read["env"]["DRY_RUN"] == "${{ steps.mode.outputs.dry_run }}"
    assert (
        'git merge-base --is-ancestor "${commit}" refs/remotes/origin/main'
        in read["run"]
    )
    assert '[[ "${in_main}" != "true" && "${DRY_RUN}" == "false" ]]' in read["run"]
    assert not any(write in read["run"] for write in WRITES)
    first_write = min(
        index
        for index, step in enumerate(steps)
        if any(write in step_source(step) for write in WRITES)
    )
    assert names.index("Read what Stage runs") < first_write
    refuse = steps[names.index("Refuse to write in a dry run and re-check stage")]
    assert "compare/${COMMIT}...main" in refuse["run"]
    assert '"${status}" == "identical" || "${status}" == "ahead"' in refuse["run"]


# The image version guard of each button: the step, the version it must match.
VERSION_GUARDS = {
    "promote-stage.yml": (
        "plan",
        "Check the image version against the candidate",
        "${{ steps.dev.outputs.digest }}",
        "${{ steps.rc.outputs.version }}",
        "candidate",
    ),
    "release.yml": (
        "release",
        "Check the image version against the release",
        "${{ steps.stage.outputs.digest }}",
        "${{ steps.rel.outputs.version }}",
        "release",
    ),
}


@pytest.mark.parametrize("name", ONE_BUTTON)
def test_the_image_version_label_is_checked_before_any_write(name: str) -> None:
    job_id, step_name, digest, want, noun = VERSION_GUARDS[name]
    steps = load(name)["jobs"][job_id]["steps"]
    names = [step.get("name") for step in steps]
    guard = steps[names.index(step_name)]
    # It runs in a dry run too, so a dry run reports a mismatch.
    assert "if" not in guard
    assert guard["env"] == {"DIGEST": digest, "WANT": want}
    assert '.Labels["org.opencontainers.image.version"] // empty' in guard["run"]
    assert '[[ "${version}" == "${WANT}" ]]' in guard["run"]
    assert (
        f"the image is version ${{version}}; the {noun} is ${{WANT}}. "
        "Bump the version on development first. Nothing was written." in guard["run"]
    )
    assert "the image predates the version label" in guard["run"]
    assert not any(write in guard["run"] for write in WRITES)
    # The version it compares with is worked out by an earlier step of the job.
    source_step = want.split(".")[1]
    ids = [step.get("id") for step in steps]
    assert ids.index(source_step) < names.index(step_name)
    if name == "release.yml":
        first_write = min(
            index
            for index, step in enumerate(steps)
            if any(write in step_source(step) for write in WRITES)
        )
        assert names.index(step_name) < first_write
    else:
        # Every write of Promote - Stage is in the promote job, after the plan.
        jobs = load(name)["jobs"]
        assert not any(
            any(write in step_source(step) for write in WRITES) for step in steps
        )
        assert "plan" in jobs["promote"]["needs"]


def run_version_guard(
    tmp_path: Path, name: str, labels: dict[str, str], want: str
) -> subprocess.CompletedProcess[str]:
    step_name = VERSION_GUARDS[name][1]
    bin_dir = tmp_path / "bin"
    bin_dir.mkdir()
    docker = bin_dir / "docker"
    image = json.dumps({"config": {"Labels": labels}})
    docker.write_text(f"#!/bin/sh\ncat <<'JSON'\n{image}\nJSON\n", encoding="utf-8")
    docker.chmod(0o755)
    job_id = VERSION_GUARDS[name][0]
    steps = load(name)["jobs"][job_id]["steps"]
    script = next(step["run"] for step in steps if step.get("name") == step_name)
    return run_check(
        tmp_path,
        script,
        PATH=f"{bin_dir}{os.pathsep}{os.environ['PATH']}",
        IMAGE="ghcr.io/theriark/revrook-ce",
        DIGEST=DIGEST_A,
        WANT=want,
    )


@pytest.mark.parametrize("name", ONE_BUTTON)
def test_the_version_guard_passes_on_the_same_version(
    tmp_path: Path, name: str
) -> None:
    labels = {"org.opencontainers.image.version": "27.0.0"}
    assert run_version_guard(tmp_path, name, labels, "27.0.0").returncode == 0


@pytest.mark.parametrize("name", ONE_BUTTON)
def test_the_version_guard_refuses_another_version(tmp_path: Path, name: str) -> None:
    noun = VERSION_GUARDS[name][4]
    labels = {"org.opencontainers.image.version": "27.0.0"}
    result = run_version_guard(tmp_path, name, labels, "27.1.0")
    assert result.returncode == 1
    assert (
        f"the image is version 27.0.0; the {noun} is 27.1.0. "
        "Bump the version on development first. Nothing was written." in result.stdout
    )


@pytest.mark.parametrize("name", ONE_BUTTON)
def test_the_version_guard_refuses_an_image_without_the_label(
    tmp_path: Path, name: str
) -> None:
    labels = {"org.opencontainers.image.revision": "a" * 40}
    result = run_version_guard(tmp_path, name, labels, "27.0.0")
    assert result.returncode == 1
    assert "the image predates the version label" in result.stdout
    assert "A fresh Development build is needed" in result.stdout


def test_the_job_names_that_other_workflows_grep_for_exist() -> None:
    names = {key: value["name"] for key, value in load("ci.yml")["jobs"].items()}
    assert names["deploy-development"] == DEVELOPMENT_JOB
    assert DEVELOPMENT_JOB in text("promote-stage.yml")


def test_every_action_is_pinned_to_a_full_commit_sha() -> None:
    for path in sorted(WORKFLOWS.glob("*.yml")):
        for line in path.read_text(encoding="utf-8").splitlines():
            match = re.search(r"uses:\s*(\S+)", line)
            if match and not match.group(1).startswith("./"):
                assert re.search(r"@[0-9a-f]{40}$", match.group(1)), (path.name, line)


@pytest.mark.parametrize("name", sorted(path.name for path in WORKFLOWS.glob("*.yml")))
def test_every_script_is_valid_bash(name: str, tmp_path: Path) -> None:
    for index, block in enumerate(run_blocks(name)):
        script = tmp_path / f"{name}-{index}.sh"
        script.write_text(re.sub(r"\$\{\{.*?\}\}", "EXPR", block), encoding="utf-8")
        result = subprocess.run(
            ["bash", "-n", str(script)], capture_output=True, text=True, check=False
        )
        assert result.returncode == 0, (name, index, result.stderr)


def test_the_tag_script_is_valid_bash() -> None:
    result = subprocess.run(
        ["bash", "-n", str(TAGS_SCRIPT)], capture_output=True, text=True, check=False
    )
    assert result.returncode == 0, result.stderr


def test_the_merge_script_is_gone() -> None:
    # A maintainer merges stage into main; no workflow plans or builds it.
    assert not (ROOT / ".github" / "scripts" / "release_merge.sh").exists()


# --- the release tag script on a throwaway repository ---------------------------


def git(repo: Path, *args: str) -> str:
    env = {
        **os.environ,
        "GIT_AUTHOR_NAME": "test",
        "GIT_AUTHOR_EMAIL": "test@example.com",
        "GIT_COMMITTER_NAME": "test",
        "GIT_COMMITTER_EMAIL": "test@example.com",
        "GIT_CONFIG_GLOBAL": os.devnull,
        "GIT_CONFIG_NOSYSTEM": "1",
    }
    result = subprocess.run(
        ["git", "-C", str(repo), *args],
        capture_output=True,
        text=True,
        check=True,
        env=env,
    )
    return result.stdout.strip()


@pytest.fixture
def repo(tmp_path: Path) -> Path:
    git(tmp_path, "init", "-q")
    return tmp_path


def commit(repo: Path) -> str:
    git(repo, "commit", "-q", "--allow-empty", "-m", "change")
    return git(repo, "rev-parse", "HEAD")


def tag(repo: Path, name: str, sha: str, digest: str | None = None) -> None:
    message = json.dumps({"imageDigest": digest} if digest else {})
    git(repo, "tag", "-a", name, sha, "-m", message)


def tags(repo: Path, mode: str, sha: str, digest: str) -> dict[str, str]:
    result = subprocess.run(
        ["bash", str(TAGS_SCRIPT), mode, sha, digest],
        cwd=repo,
        capture_output=True,
        text=True,
        check=False,
    )
    if result.returncode != 0:
        return {"error": result.stderr.strip()}
    return dict(line.split("=", 1) for line in result.stdout.splitlines())


def test_the_first_candidate_is_27_0_0_rc_1(repo: Path) -> None:
    sha = commit(repo)
    tag(repo, "v28.0.0-rc.5", sha, DIGEST_B)
    tag(repo, "v1.2.3", sha)
    assert tags(repo, "next", sha, DIGEST_A) == {
        "version": "27.0.0",
        "tag": "v27.0.0-rc.1",
        "exists": "false",
    }


def test_the_same_commit_and_digest_reuse_their_candidate(repo: Path) -> None:
    first = commit(repo)
    tag(repo, "v27.0.0-rc.1", first, DIGEST_A)
    second = commit(repo)
    tag(repo, "v27.0.0-rc.2", second, DIGEST_A)
    assert tags(repo, "next", first, DIGEST_A)["tag"] == "v27.0.0-rc.1"
    assert tags(repo, "next", first, DIGEST_A)["exists"] == "true"
    assert tags(repo, "next", first, DIGEST_B) == {
        "version": "27.0.0",
        "tag": "v27.0.0-rc.3",
        "exists": "false",
    }


def test_after_a_release_the_next_feature_version_opens(repo: Path) -> None:
    released = commit(repo)
    tag(repo, "v27.0.0-rc.1", released, DIGEST_A)
    tag(repo, "v27.0.0", released)
    assert tags(repo, "next", commit(repo), DIGEST_B)["tag"] == "v27.1.0-rc.1"


def test_an_open_fix_line_continues(repo: Path) -> None:
    released = commit(repo)
    tag(repo, "v27.0.0", released)
    tag(repo, "v27.0.1-rc.1", commit(repo), DIGEST_A)
    assert tags(repo, "next", commit(repo), DIGEST_B)["tag"] == "v27.0.1-rc.2"


def test_a_line_below_the_last_release_is_ignored(repo: Path) -> None:
    sha = commit(repo)
    tag(repo, "v27.0.0", sha)
    tag(repo, "v27.0.1-rc.1", sha, DIGEST_A)
    tag(repo, "v27.1.0", commit(repo))
    assert tags(repo, "next", commit(repo), DIGEST_B)["tag"] == "v27.2.0-rc.1"


def test_a_released_commit_is_not_promoted_again(repo: Path) -> None:
    released = commit(repo)
    tag(repo, "v27.0.0-rc.1", released, DIGEST_A)
    tag(repo, "v27.0.0", released)
    # Without the guard this minted v27.1.0-rc.1 for the same code.
    error = tags(repo, "next", released, DIGEST_A)["error"]
    assert "already released as v27.0.0" in error
    assert "error" in tags(repo, "next", released, DIGEST_B)


def test_a_lightweight_candidate_stops_the_run(repo: Path) -> None:
    sha = commit(repo)
    git(repo, "tag", "v27.0.0-rc.1", sha)
    assert "not an annotated tag" in tags(repo, "next", sha, DIGEST_A)["error"]


def test_the_current_candidate_is_the_highest_that_seals_stage(repo: Path) -> None:
    sha = commit(repo)
    tag(repo, "v27.0.0-rc.1", sha, DIGEST_A)
    tag(repo, "v27.0.0-rc.2", sha, DIGEST_B)
    tag(repo, "v27.0.0-rc.3", sha, DIGEST_A)
    assert tags(repo, "current", sha, DIGEST_A) == {
        "version": "27.0.0",
        "tag": "v27.0.0-rc.3",
        "exists": "true",
    }
    assert "error" in tags(repo, "current", commit(repo), DIGEST_A)


# --- the read-only branch checks on a throwaway repository -----------------------


def snippet(name: str, step_name: str, start: str, end: str) -> str:
    """The lines of a step's script from the one containing start to the line end."""
    for job in load(name)["jobs"].values():
        for step in job["steps"]:
            if step.get("name") != step_name:
                continue
            lines = step["run"].splitlines()
            first = next(i for i, line in enumerate(lines) if start in line)
            last = next(i for i in range(first, len(lines)) if lines[i].strip() == end)
            return "\n".join(lines[first : last + 1])
    raise AssertionError(step_name)


def run_check(repo: Path, script: str, **env: str) -> subprocess.CompletedProcess[str]:
    return subprocess.run(
        ["bash", "-euo", "pipefail", "-c", script],
        cwd=repo,
        capture_output=True,
        text=True,
        check=False,
        env={
            "PATH": os.environ["PATH"],
            "HOME": str(repo),
            "GIT_CONFIG_GLOBAL": os.devnull,
            "GIT_CONFIG_NOSYSTEM": "1",
            **env,
        },
    )


def forward_only(
    repo: Path, stage: str, target: str
) -> subprocess.CompletedProcess[str]:
    git(repo, "update-ref", "refs/remotes/origin/stage", stage)
    script = snippet(
        "promote-stage.yml",
        "Check that stage can fast-forward to the commit",
        'stage_sha="$(git rev-parse refs/remotes/origin/stage)"',
        "}",
    )
    return run_check(repo, script, COMMIT=target)


def test_promote_passes_when_stage_can_fast_forward(repo: Path) -> None:
    stage = commit(repo)
    target = commit(repo)
    assert forward_only(repo, stage, target).returncode == 0
    assert forward_only(repo, target, target).returncode == 0


def test_promote_refuses_when_stage_is_ahead_or_diverged(repo: Path) -> None:
    base = commit(repo)
    target = commit(repo)
    ahead = forward_only(repo, target, base)
    assert ahead.returncode == 1
    assert "is not an ancestor of the commit Development runs" in ahead.stdout
    git(repo, "checkout", "-q", "-b", "side", base)
    # Its own message: an empty commit on base made in the same second as target
    # would otherwise be target itself.
    git(repo, "commit", "-q", "--allow-empty", "-m", "side")
    diverged = git(repo, "rev-parse", "HEAD")
    assert diverged != target
    assert forward_only(repo, diverged, target).returncode == 1


def main_check(
    repo: Path, main: str, head: str, dry_run: str
) -> subprocess.CompletedProcess[str]:
    git(repo, "update-ref", "refs/remotes/origin/main", main)
    script = snippet("release.yml", "Read what Stage runs", "in_main=false", "fi")
    script += '\necho "in_main=${in_main}"'
    return run_check(repo, script, commit=head, DRY_RUN=dry_run)


def test_a_real_release_needs_main_to_contain_the_stage_head(repo: Path) -> None:
    before = commit(repo)
    head = commit(repo)
    merged = main_check(repo, head, head, "false")
    assert merged.returncode == 0
    assert "in_main=true" in merged.stdout
    missing = main_check(repo, before, head, "false")
    assert missing.returncode == 1
    assert "does not contain the stage head" in missing.stdout


def test_a_dry_release_only_reports_whether_main_contains_stage(repo: Path) -> None:
    before = commit(repo)
    head = commit(repo)
    result = main_check(repo, before, head, "true")
    assert result.returncode == 0
    assert "in_main=false" in result.stdout
