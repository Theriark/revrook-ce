"""Static checks of the container files.

These do not replace running the stack (merge gate checks 8 and 9); they catch
drift in the settings the plan fixes: port 8080, uid 10001, hashed installs.
"""

import re
import shutil
import subprocess
from pathlib import Path

import pytest
import yaml

ROOT = Path(__file__).resolve().parent.parent
DOCKERFILE = (ROOT / "Dockerfile").read_text(encoding="utf-8")
COMPOSE = yaml.safe_load((ROOT / "docker-compose.yml").read_text(encoding="utf-8"))


def test_dockerfile_is_a_two_stage_non_root_hashed_build() -> None:
    assert DOCKERFILE.count("FROM python:3.12-slim") == 2
    assert "AS builder" in DOCKERFILE
    assert "pip install --require-hashes --no-deps -r requirements.txt" in DOCKERFILE
    assert "USER 10001:10001" in DOCKERFILE
    assert "EXPOSE 8080" in DOCKERFILE
    assert "HEALTHCHECK" in DOCKERFILE
    assert "/healthz" in DOCKERFILE
    assert "ROLE=all" in DOCKERFILE


def test_dockerfile_declares_the_static_oci_labels() -> None:
    final = DOCKERFILE.split("FROM python:3.12-slim\n")[-1]
    labels = dict(re.findall(r'(org\.opencontainers\.image\.[a-z]+)="([^"]*)"', final))
    assert labels == {
        "org.opencontainers.image.title": "Revrook-CE",
        "org.opencontainers.image.description": (
            "Client security posture, insurance evidence and QBR reports for small "
            "MSPs (Community Edition)."
        ),
        "org.opencontainers.image.vendor": "Theriark",
        "org.opencontainers.image.licenses": "MIT",
    }
    # CI sets version, source and revision on the one image it builds.
    assert "org.opencontainers.image.revision" not in DOCKERFILE


def test_three_is_fetched_in_the_builder_and_only_the_files_reach_the_image() -> None:
    builder, final = DOCKERFILE.split("FROM python:3.12-slim\n")
    assert "source=tools/fetch_three.py" in builder
    assert "python /mnt/fetch_three.py --dest /build/three" in builder
    assert "/mnt/fetch_three.py --dest /build/three --check" in builder
    code = [line for line in final.splitlines() if not line.startswith("#")]
    assert not any("tools" in line or "fetch_three" in line for line in code)
    assert "COPY --from=builder /build/three/three.module.js" in final
    assert "/build/three/three.core.js" in final


def test_dockerfile_never_touches_the_development_lock() -> None:
    assert "requirements-dev" not in DOCKERFILE
    assert "pytest" not in DOCKERFILE


def test_compose_has_web_worker_and_db_on_postgres_16() -> None:
    services = COMPOSE["services"]
    assert set(services) == {"web", "worker", "db"}
    assert services["db"]["image"].startswith("postgres:16@sha256:")
    assert services["web"]["ports"] == ["8080:8080"]
    assert services["web"]["environment"]["ROLE"] == "web"
    assert services["worker"]["environment"]["ROLE"] == "worker"
    assert "ports" not in services["worker"]
    assert "ports" not in services["db"]


@pytest.mark.parametrize("service", ["web", "worker"])
def test_app_services_are_read_only_with_tmpfs(service: str) -> None:
    definition = COMPOSE["services"][service]
    assert definition["read_only"] is True
    assert "/tmp" in definition["tmpfs"]
    assert definition["depends_on"]["db"]["condition"] == "service_healthy"


def test_compose_keeps_keys_out_of_the_file() -> None:
    environment = COMPOSE["services"]["web"]["environment"]
    assert environment["SECRET_KEY"].startswith("${SECRET_KEY:?")
    assert environment["FERNET_KEY"].startswith("${FERNET_KEY:?")


def test_worker_has_its_own_health_check_that_reads_its_command_line() -> None:
    # `docker compose up --wait` rejects a service without a health check, and
    # the web health check (port 8080) does not apply to the worker.
    worker = COMPOSE["services"]["worker"]
    health = worker["healthcheck"]
    assert health.get("disable") is not True
    assert health["test"][0] == "CMD"
    assert "/proc/1/cmdline" in " ".join(health["test"])
    assert "8080" not in " ".join(health["test"])
    assert worker["command"] == ["worker"]
    for key in ("interval", "timeout", "retries", "start_period"):
        assert key in health


def test_no_service_depends_on_a_service_without_a_health_check() -> None:
    services = COMPOSE["services"]
    for definition in services.values():
        for name, condition in definition.get("depends_on", {}).items():
            if condition["condition"] == "service_healthy":
                assert "test" in services[name].get("healthcheck", {}), name


@pytest.mark.skipif(shutil.which("bash") is None, reason="bash is not installed")
@pytest.mark.parametrize(
    "script",
    [
        "scripts/e2e/base.sh",
        "scripts/e2e/control_library.sh",
        "scripts/e2e/operations.sh",
        "scripts/restore_check.sh",
        "scripts/check_image_packages.sh",
    ],
)
def test_shell_scripts_parse(script: str) -> None:
    result = subprocess.run(
        ["bash", "-n", str(ROOT / script)],
        capture_output=True,
        text=True,
        check=False,
    )
    assert result.returncode == 0, result.stderr


def test_compose_database_password_comes_from_the_env_file() -> None:
    # Datadog IaC "hardcoded credential": the password is never written in the
    # compose file, and web, worker and db read the same variable.
    text = (ROOT / "docker-compose.yml").read_text(encoding="utf-8")
    assert "local-dev-only-not-a-secret" not in text
    services = COMPOSE["services"]
    required = "${POSTGRES_PASSWORD:?copy .env.example to .env}"
    assert services["db"]["environment"]["POSTGRES_PASSWORD"] == required
    for service in ("web", "worker"):
        url = services[service]["environment"]["DATABASE_URL"]
        assert required + "@db:5432/" in url
    example = (ROOT / ".env.example").read_text(encoding="utf-8")
    assert any(line.startswith("POSTGRES_PASSWORD=") for line in example.splitlines())


def test_ci_postgres_services_use_the_compose_digest() -> None:
    digest = COMPOSE["services"]["db"]["image"]
    workflow = (ROOT / ".github" / "workflows" / "ci.yml").read_text(encoding="utf-8")
    images = re.findall(r"image: (postgres:\S+)", workflow)
    assert images and all(image == digest for image in images)
