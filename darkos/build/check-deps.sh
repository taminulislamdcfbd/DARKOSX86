#!/usr/bin/env bash
# DARKOS X86 Build Host Prerequisite Checker
set -euo pipefail

REQUIRED_TOOLS=(
  debootstrap
  mksquashfs
  xorriso
  grub-mkrescue
  python3
  bash
  sha256sum
  tar
  curl
)

OPTIONAL_TOOLS=(
  qemu-system-i386
  qemu-system-x86_64
  convert
  desktop-file-validate
)

echo "DARKOS Build Host Dependency Check"
echo "----------------------------------"

MISSING=0
for tool in "${REQUIRED_TOOLS[@]}"; do
  if path="$(command -v "${tool}" 2>/dev/null)"; then
    printf "  [OK]      %-20s -> %s\n" "${tool}" "${path}"
  else
    printf "  [MISSING] %-20s\n" "${tool}"
    MISSING=1
  fi
done

# Check ISOLINUX / SYSLINUX BIOS boot assets
ISOLINUX_BIN=""
for p in /usr/lib/ISOLINUX/isolinux.bin /usr/share/syslinux/isolinux.bin; do
  if [[ -f "${p}" ]]; then ISOLINUX_BIN="${p}"; break; fi
done
if [[ -n "${ISOLINUX_BIN}" ]]; then
  printf "  [OK]      %-20s -> %s\n" "isolinux.bin" "${ISOLINUX_BIN}"
else
  printf "  [MISSING] %-20s\n" "isolinux.bin (install package: isolinux)"
  MISSING=1
fi

ISOHDPFX=""
for p in /usr/lib/ISOLINUX/isohdpfx.bin /usr/lib/syslinux/mbr/isohdpfx.bin /usr/share/syslinux/isohdpfx.bin; do
  if [[ -f "${p}" ]]; then ISOHDPFX="${p}"; break; fi
done
if [[ -n "${ISOHDPFX}" ]]; then
  printf "  [OK]      %-20s -> %s\n" "isohdpfx.bin" "${ISOHDPFX}"
else
  printf "  [MISSING] %-20s\n" "isohdpfx.bin (install package: isolinux syslinux-common)"
  MISSING=1
fi

echo
echo "Optional Tools:"
for tool in "${OPTIONAL_TOOLS[@]}"; do
  if path="$(command -v "${tool}" 2>/dev/null)"; then
    printf "  [OK]      %-20s -> %s\n" "${tool}" "${path}"
  else
    printf "  [SKIP]    %-20s (optional)\n" "${tool}"
  fi
done

if [[ "${MISSING}" -ne 0 ]]; then
  echo
  echo "ERROR: One or more required ISO build prerequisites are missing." >&2
  exit 1
fi

echo
echo "All required DARKOS ISO build dependencies are satisfied."
