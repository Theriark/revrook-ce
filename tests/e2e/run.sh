#!/usr/bin/env bash
# End-to-end scripts, run by CI check 9 against the compose stack.
# The workflow files stay unchanged: they call this one file, and each new part of
# the application adds its script here. Run with: bash tests/e2e/run.sh
set -euo pipefail

ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/../.." && pwd)"

bash "${ROOT}/scripts/e2e/phase_02.sh"
bash "${ROOT}/scripts/e2e/phase_03.sh"
bash "${ROOT}/scripts/e2e/phase_04.sh"
bash "${ROOT}/scripts/e2e/phase_05.sh"
bash "${ROOT}/scripts/e2e/phase_07.sh"
bash "${ROOT}/scripts/e2e/phase_08.sh"
bash "${ROOT}/scripts/e2e/phase_09.sh"
bash "${ROOT}/scripts/e2e/phase_10.sh"
# The quick start of docs/quick-start.md, timed.
bash "${ROOT}/scripts/e2e/phase_11.sh"
# Backup and restore into a second database (docs/operations.md).
bash "${ROOT}/scripts/restore_check.sh"
