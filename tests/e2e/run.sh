#!/usr/bin/env bash
# End-to-end scripts, run by CI check 9 against the compose stack.
# The workflow calls this one file; each end-to-end script is listed here. Run with: bash tests/e2e/run.sh
set -euo pipefail

ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/../.." && pwd)"

bash "${ROOT}/scripts/e2e/evidence_store.sh"
bash "${ROOT}/scripts/e2e/microsoft_importers.sh"
bash "${ROOT}/scripts/e2e/generic_importers.sh"
bash "${ROOT}/scripts/e2e/control_library.sh"
bash "${ROOT}/scripts/e2e/dns_check.sh"
bash "${ROOT}/scripts/e2e/reports.sh"
bash "${ROOT}/scripts/e2e/web_interface.sh"
bash "${ROOT}/scripts/e2e/operations.sh"
# The quick start of docs/quick-start.md, timed.
bash "${ROOT}/scripts/e2e/quick_start.sh"
# Backup and restore into a second database (docs/operations.md).
bash "${ROOT}/scripts/restore_check.sh"
