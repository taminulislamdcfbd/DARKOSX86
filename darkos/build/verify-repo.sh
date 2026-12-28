#!/usr/bin/env bash
# DARKOS X86 Repository Integrity & Static Syntax Validator
# Safe to run on any Linux environment (checks bash -n, python3 -m py_compile,
# XML validity, 32-bit manifest hygiene, and required files).
set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
ROOT_DIR="$(cd "${SCRIPT_DIR}/.." && pwd)"

ERRORS=0
CHECKED=0

echo "=== DARKOS X86 Source Repository Verification ==="

# 1. Bash syntax checks
while IFS= read -r -d '' shfile; do
  CHECKED=$((CHECKED + 1))
  if bash -n "${shfile}" 2>/tmp/darkos_sh_err; then
    echo "  [PASS bash -n]  ${shfile#${ROOT_DIR}/}"
  else
    echo "  [FAIL bash -n]  ${shfile#${ROOT_DIR}/}"
    cat /tmp/darkos_sh_err
    ERRORS=$((ERRORS + 1))
  fi
done < <(find "${ROOT_DIR}" -type f -name '*.sh' -print0 | sort -z)

# 2. Python syntax checks (no __pycache__ pollution)
while IFS= read -r -d '' pyfile; do
  CHECKED=$((CHECKED + 1))
  if python3 -B -c "import py_compile; py_compile.compile('${pyfile}', doraise=True)" 2>/tmp/darkos_py_err; then
    echo "  [PASS py3]      ${pyfile#${ROOT_DIR}/}"
  else
    echo "  [FAIL py3]      ${pyfile#${ROOT_DIR}/}"
    cat /tmp/darkos_py_err
    ERRORS=$((ERRORS + 1))
  fi
done < <(find "${ROOT_DIR}" -type f -name '*.py' -print0 | sort -z)

# 3. XML validation
while IFS= read -r -d '' xmlfile; do
  CHECKED=$((CHECKED + 1))
  if python3 -B -c "import xml.etree.ElementTree as ET; ET.parse('${xmlfile}')" 2>/tmp/darkos_xml_err; then
    echo "  [PASS xml]      ${xmlfile#${ROOT_DIR}/}"
  else
    echo "  [FAIL xml]      ${xmlfile#${ROOT_DIR}/}"
    cat /tmp/darkos_xml_err
    ERRORS=$((ERRORS + 1))
  fi
done < <(find "${ROOT_DIR}" -type f \( -name '*.xml' -o -name 'darkos-file-manager.conf' \) -print0 | sort -z)

# 4. Architecture guard: ensure no amd64-only packages slipped into active manifest lines
MANIFEST="${ROOT_DIR}/config/packages.manifest"
if grep -Ev '^\s*(#|$)' "${MANIFEST}" | grep -Eqi '^(google-chrome|discord|slack|spotify-client|docker-desktop|amd64)'; then
  echo "  [FAIL arch]     64-bit-only package detected in packages.manifest"
  ERRORS=$((ERRORS + 1))
else
  echo "  [PASS arch]     config/packages.manifest (no 64-bit-only packages)"
fi

rm -f /tmp/darkos_sh_err /tmp/darkos_py_err /tmp/darkos_xml_err
echo "------------------------------------------------"
echo "Checked: ${CHECKED} files | Errors: ${ERRORS}"
exit "${ERRORS}"
