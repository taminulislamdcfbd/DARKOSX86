#!/usr/bin/env bash
# Verifies that the external Debian/Ubuntu build host has all required tools for DARKOS-X86.iso.
set -euo pipefail

REQUIRED_CMDS=(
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

REQUIRED_FILES=(
  /usr/lib/ISOLINUX/isolinux.bin
  /usr/lib/ISOLINUX/isohdpfx.bin
  /usr/lib/syslinux/modules/bios/vesamenu.c32
)

MISSING=0
echo "DARKOS Build Host Dependency Check"
echo "----------------------------------"
for cmd in "${REQUIRED_CMDS[@]}"; do
  if command -v "${cmd}" >/dev/null 2>&1; then
    echo "  [OK]      ${cmd} -> $(command -v "${cmd}")"
  else
    echo "  [MISSING] ${cmd}"
    MISSING=$((MISSING + 1))
  fi
done

for f in "${REQUIRED_FILES[@]}"; do
  if [[ -f "${f}" ]]; then
    echo "  [OK]      ${f}"
  else
    echo "  [MISSING] ${f} (install isolinux syslinux-common)"
    MISSING=$((MISSING + 1))
  fi
done

if [[ "${MISSING}" -gt 0 ]]; then
  echo ""
  echo "Install missing tools on Debian/Ubuntu with:"
  echo "  sudo apt-get update && sudo apt-get install -y debootstrap squashfs-tools xorriso isolinux syslinux-common grub-pc-bin grub-common mtools qemu-system-x86 python3 curl imagemagick"
  exit 1
fi
echo "All build dependencies are present."
