#!/usr/bin/env bash
# DARKOS X86 Repository Integrity & Syntax Verifier
# Safe to run on any Linux host without root or ISO build tools.
set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
ROOT_DIR="$(cd "${SCRIPT_DIR}/.." && pwd)"

ERRORS=0
CHECKED=0

pass() { printf "  [OK]   %s\n" "$1"; }
fail() { printf "  [FAIL] %s\n" "$1" >&2; ERRORS=$((ERRORS + 1)); }

echo "DARKOS X86 Repository Verification"
echo "----------------------------------"

# 1. Shell script syntax checks
echo "[1/5] Checking shell scripts (bash -n)..."
while IFS= read -r -d '' f; do
  CHECKED=$((CHECKED + 1))
  if bash -n "${f}" 2>&1; then
    pass "${f#${ROOT_DIR}/}"
  else
    fail "Syntax error in ${f#${ROOT_DIR}/}"
  fi
done < <(find "${ROOT_DIR}" -type f -name '*.sh' -print0 | sort -z)

# 2. Python syntax checks
echo "[2/5] Checking Python scripts (py_compile)..."
while IFS= read -r -d '' f; do
  CHECKED=$((CHECKED + 1))
  if python3 -m py_compile "${f}" 2>&1; then
    pass "${f#${ROOT_DIR}/}"
  else
    fail "Syntax error in ${f#${ROOT_DIR}/}"
  fi
done < <(find "${ROOT_DIR}" -type f -name '*.py' -print0 | sort -z)

# 3. XML configuration checks
echo "[3/5] Checking XML configuration files..."
while IFS= read -r -d '' f; do
  CHECKED=$((CHECKED + 1))
  if python3 -c "import xml.etree.ElementTree as ET, sys; ET.parse(sys.argv[1])" "${f}" 2>&1; then
    pass "${f#${ROOT_DIR}/}"
  else
    fail "Invalid XML in ${f#${ROOT_DIR}/}"
  fi
done < <(find "${ROOT_DIR}" -type f -name '*.xml' -print0 | sort -z)

# 4. Ensure package manifest contains zero 64-bit-only (amd64) packages
echo "[4/5] Checking 32-bit manifest policy..."
MANIFEST="${ROOT_DIR}/config/packages.manifest"
if [[ -f "${MANIFEST}" ]]; then
  CHECKED=$((CHECKED + 1))
  if grep -Ev '^\s*(#|$)' "${MANIFEST}" | grep -Eq '(:amd64|amd64|google-chrome-stable|obs-studio)'; then
    fail "64-bit or unsupported OpenGL3.3+ package found in packages.manifest"
  else
    pass "config/packages.manifest (strictly i386-compatible)"
  fi
else
  fail "Missing config/packages.manifest"
fi

# 5. Check critical branding & Polkit assets
echo "[5/5] Checking required branding & desktop assets..."
for asset in \
  "branding/assets/darkos-wallpaper.png" \
  "branding/assets/darkos-start-logo.png" \
  "desktop/themes/DARKOS-Obsidian/gtk-3.0/gtk.css" \
  "desktop/themes/DARKOS-Obsidian/gtk-2.0/gtkrc" \
  "boot/plymouth/darkos/darkos.plymouth" \
  "boot/plymouth/darkos/darkos.script" \
  "boot/isolinux/isolinux.cfg" \
  "boot/grub/grub.cfg" \
  "base/polkit/49-darkos-nopasswd.rules"; do
  CHECKED=$((CHECKED + 1))
  if [[ -f "${ROOT_DIR}/${asset}" ]]; then
    pass "${asset}"
  else
    fail "Missing required asset: ${asset}"
  fi
done

echo "----------------------------------"
echo "Verified ${CHECKED} files/assets with ${ERRORS} error(s)."
if [[ "${ERRORS}" -ne 0 ]]; then
  exit 1
fi
