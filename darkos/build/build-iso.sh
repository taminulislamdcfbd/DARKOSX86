#!/usr/bin/env bash
# DARKOS X86 Master ISO Builder (Hybrid Legacy BIOS i386/i686)
# Runs all build stages cleanly and emits out/DARKOS-X86.iso + SHA-256 checksum.
set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
ROOT_DIR="$(cd "${SCRIPT_DIR}/.." && pwd)"
# shellcheck source=../config/architecture.conf
source "${ROOT_DIR}/config/architecture.conf"

WORK_DIR="${WORK_DIR:-${ROOT_DIR}/work}"
CHROOT_DIR="${CHROOT_DIR:-${WORK_DIR}/chroot}"
ISO_ROOT="${ISO_ROOT:-${WORK_DIR}/iso-root}"
OUT_DIR="${OUT_DIR:-${ROOT_DIR}/out}"
ISO_PATH="${OUT_DIR}/${ISO_FILENAME}"

if [[ "${EUID}" -ne 0 ]]; then
  echo "ERROR: build-iso.sh must run as root (sudo ./build/build-iso.sh)." >&2
  exit 1
fi

"${SCRIPT_DIR}/check-deps.sh"

mkdir -p "${WORK_DIR}" "${OUT_DIR}"

# Optional Stage 2: Custom Linux 6.1 LTS i686 kernel compilation
if [[ "${BUILD_CUSTOM_KERNEL:-0}" == "1" ]]; then
  echo "[DARKOS Build] Compiling custom 32-bit i686 kernel..."
  WORK_DIR="${WORK_DIR}/kernel" OUTPUT_DIR="${WORK_DIR}/debs" \
    bash "${ROOT_DIR}/kernel/build-kernel.sh"
  mkdir -p "${CHROOT_DIR}/tmp/darkos-build/custom-debs"
  cp -f "${WORK_DIR}/debs"/linux-image-*darkos*.deb "${CHROOT_DIR}/tmp/darkos-build/custom-debs/" || true
fi

# Stage 4: Build Debian 12 Bookworm (i386) rootfs
echo "[DARKOS Build] Building base rootfs..."
CHROOT_DIR="${CHROOT_DIR}" bash "${ROOT_DIR}/base/build-base.sh"

# Stage 5: Assemble SquashFS live filesystem + kernel/initrd
echo "[DARKOS Build] Assembling live SquashFS..."
CHROOT_DIR="${CHROOT_DIR}" ISO_ROOT="${ISO_ROOT}" bash "${ROOT_DIR}/live/build-live.sh"

# Stage 6: Populate ISOLINUX / SYSLINUX BIOS boot modules defensively
echo "[DARKOS Build] Copying ISOLINUX/SYSLINUX BIOS modules..."
mkdir -p "${ISO_ROOT}/isolinux"

copy_first_found() {
  local target_name="$1"
  shift
  for src in "$@"; do
    if [[ -f "${src}" ]]; then
      cp -f "${src}" "${ISO_ROOT}/isolinux/${target_name}"
      echo "  + ${target_name} <- ${src}"
      return 0
    fi
  done
  return 1
}

copy_first_found "isolinux.bin" \
  /usr/lib/ISOLINUX/isolinux.bin \
  /usr/share/syslinux/isolinux.bin \
  || { echo "ERROR: isolinux.bin not found." >&2; exit 1; }

ISOHDPFX=""
for p in /usr/lib/ISOLINUX/isohdpfx.bin /usr/lib/syslinux/mbr/isohdpfx.bin /usr/share/syslinux/isohdpfx.bin; do
  if [[ -f "${p}" ]]; then ISOHDPFX="${p}"; break; fi
done
[[ -n "${ISOHDPFX}" ]] || { echo "ERROR: isohdpfx.bin not found." >&2; exit 1; }

for mod in ldlinux.c32 vesamenu.c32 menu.c32 libcom32.c32 libutil.c32 poweroff.c32; do
  copy_first_found "${mod}" \
    "/usr/lib/syslinux/modules/bios/${mod}" \
    "/usr/share/syslinux/${mod}" \
    "/usr/lib/ISOLINUX/${mod}" \
    || echo "  ! Optional module skipped: ${mod}"
done

# Stage 7: Build hybrid Legacy BIOS ISO with xorriso
echo "[DARKOS Build] Generating hybrid ISO: ${ISO_PATH}"
rm -f "${ISO_PATH}" "${ISO_PATH}.sha256"

xorriso -as mkisofs \
  -iso-level 3 \
  -full-iso9660-filenames \
  -volid "${ISO_VOLUME_ID}" \
  -isohybrid-mbr "${ISOHDPFX}" \
  -eltorito-boot isolinux/isolinux.bin \
  -eltorito-catalog isolinux/boot.cat \
  -no-emul-boot \
  -boot-load-size 4 \
  -boot-info-table \
  -output "${ISO_PATH}" \
  "${ISO_ROOT}"

(
  cd "${OUT_DIR}"
  sha256sum "${ISO_FILENAME}" > "${ISO_FILENAME}.sha256"
)

echo "[DARKOS Build] SUCCESS!"
ls -lh "${ISO_PATH}" "${ISO_PATH}.sha256"
