#!/usr/bin/env bash
set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
REPO_ROOT="$(cd "${SCRIPT_DIR}/.." && pwd)"

INPUT_CSV="${1:-${REPO_ROOT}/templates/sample_payroll.csv}"
OUT_DIR="${2:-${REPO_ROOT}/output}"
REF_SALARY="${3:-2340000}"

echo "[1/2] Validating payroll CSV: ${INPUT_CSV}"
node "${SCRIPT_DIR}/payroll_validator.js" "${INPUT_CSV}"

echo "[2/2] Running 2026 BHXH & 5-Bracket PIT payroll engine -> ${OUT_DIR}"
if command -v python3 >/dev/null 2>&1; then
  PYTHON_BIN="python3"
elif command -v python >/dev/null 2>&1; then
  PYTHON_BIN="python"
else
  echo "Error: Python 3 is required." >&2
  exit 1
fi

"${PYTHON_BIN}" "${SCRIPT_DIR}/payroll_engine.py" \
  --input "${INPUT_CSV}" \
  --out-dir "${OUT_DIR}" \
  --ref-salary "${REF_SALARY}"
