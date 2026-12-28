#!/usr/bin/env bash
# DARKOS X86 Stage 14: Master Hybrid Legacy BIOS ISO Builder
# Produces: out/DARKOS-X86.iso and out/DARKOS-X86.iso.sha256
# Must execute as root on a Debian/Ubuntu Linux host with i386 debootstrap support.
set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
ROOT_DIR="$(cd "${SCRIPT_DIR}/.." && pwd)"
# shellcheck source=../config/architecture.conf
source "${ROOT_DIR}/config/architecture.conf"

OUT_DIR="${OUT_DIR:-${ROOT_DIR}/out}"
WORK_DIR="${WORK_DIR:-${ROOT_DIR}/work}"
ISO_ROOT="${WORK_DIR}/iso-root"
ISO_OUT="${OUT_DIR}/${ISO_FILENAME}"

if [[ "${EUID}" -ne 0 ]]; then
  echo "ERROR: build-iso.sh must run as root (sudo)." >&2
  exit 1
fi

"${SCRIPT_DIR}/check-deps.sh"
"${SCRIPT_DIR}/verify-repo.sh"

mkdir -p "${OUT_DIR}" "${WORK_DIR}"

echo "============================================================"
echo "  DARKOS X86 1.0 (i386/i686) — MASTER ISO BUILD PIPELINE"
echo "  Target Device : ${TARGET_DEVICE} (${TARGET_RAM_MB} MB RAM)"
echo "  Boot Mode     : Legacy BIOS (MBR / ISOLINUX + GRUB2 Hybrid)"
echo "  Output        : ${ISO_OUT}"
echo "============================================================"

# Optional custom kernel build (BUILD_CUSTOM_KERNEL=1)
if [[ "${BUILD_CUSTOM_KERNEL:-0}" == "1" ]]; then
  "${ROOT_DIR}/kernel/build-kernel.sh"
fi

# Stage 4: Build Debian Bookworm i386 chroot
"${ROOT_DIR}/base/build-base.sh"

# Stage 5: Build SquashFS live filesystem and staging directory
"${ROOT_DIR}/live/build-live.sh"

# Install ISOLINUX MBR & BIOS bootloader binaries into ISO staging
cp /usr/lib/ISOLINUX/isolinux.bin "${ISO_ROOT}/isolinux/isolinux.bin"
cp /usr/lib/syslinux/modules/bios/ldlinux.c32 "${ISO_ROOT}/isolinux/"
cp /usr/lib/syslinux/modules/bios/vesamenu.c32 "${ISO_ROOT}/isolinux/"
cp /usr/lib/syslinux/modules/bios/libcom32.c32 "${ISO_ROOT}/isolinux/"
cp /usr/lib/syslinux/modules/bios/libutil.c32 "${ISO_ROOT}/isolinux/"
cp /usr/lib/syslinux/modules/bios/poweroff.c32 "${ISO_ROOT}/isolinux/"

echo "[DARKOS ISO] Generating bootable hybrid ISO with xorriso..."
xorriso -as mkisofs \
  -iso-level 3 \
  -full-iso9660-filenames \
  -volid "${ISO_VOLUME_ID}" \
  -isohybrid-mbr /usr/lib/ISOLINUX/isohdpfx.bin \
  -eltorito-boot isolinux/isolinux.bin \
  -eltorito-catalog isolinux/boot.cat \
  -no-emul-boot \
  -boot-load-size 4 \
  -boot-info-table \
  -output "${ISO_OUT}" \
  "${ISO_ROOT}"

echo "[DARKOS ISO] Computing SHA-256 checksum..."
(cd "${OUT_DIR}" && sha256sum "${ISO_FILENAME}" > "${ISO_FILENAME}.sha256")

echo "============================================================"
echo "  BUILD COMPLETE"
echo "  ISO      : ${ISO_OUT}"
echo "  Checksum : ${ISO_OUT}.sha256"
ls -lh "${ISO_OUT}" "${ISO_OUT}.sha256"
cat "${ISO_OUT}.sha256"
echo "============================================================"
