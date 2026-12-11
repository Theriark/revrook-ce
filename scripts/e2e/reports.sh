#!/usr/bin/env bash
# Reports end-to-end check against a running compose stack. Run with:
#   bash scripts/e2e/reports.sh
#
# Proves, in the image that the stack runs:
#   - both reports render from a snapshot, every page has the disclaimer, a hostile
#     name is printed as text and a claim with no dated evidence blocks the export
#     (scripts/e2e/reports_check.py, run inside the web container);
#   - the image holds no PDF library: a PDF is the report printed by the browser of the
#     image (docs/reports.md, "The PDF of a report").
set -euo pipefail

BASE_URL="${BASE_URL:-http://localhost:8080}"
HERE="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"

fail() { echo "::error::reports: FAIL: $*" >&2; exit 1; }

command -v docker >/dev/null 2>&1 || fail "docker is not available"
command -v curl >/dev/null 2>&1 || fail "curl is not available"

web="$(docker ps -q \
  --filter label=com.docker.compose.project=revrook \
  --filter label=com.docker.compose.service=web | head -n 1)"
[[ -n "${web}" ]] || fail "no compose web container found by label"

code="$(curl -sS --max-time 30 -o /dev/null -w '%{http_code}' "${BASE_URL}/readyz")"
[[ "${code}" == "200" ]] || fail "/readyz returned ${code}"

docker exec -i "${web}" python - < "${HERE}/reports_check.py" \
  || fail "the report check failed inside the image"

# The image ships no PDF library: a PDF is the HTML file printed by the browser.
docker exec -i "${web}" python - <<'PY' || fail "a PDF library is present in the image"
import importlib.util

for name in ("weasyprint", "reportlab", "fpdf", "xhtml2pdf"):
    assert importlib.util.find_spec(name) is None, name
print("reports: the image holds no PDF library (the browser prints the HTML file)")
PY

echo "reports: OK"
