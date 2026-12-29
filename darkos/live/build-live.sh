#!/usr/bin/env bash
# DARKOS X86 Stage 5: Live System Assembly (SquashFS + initramfs + vmlinuz)
set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
ROOT_DIR="$(cd "${SCRIPT_DIR}/.." && pwd)"
CHROOT_DIR="${CHROOT_DIR:-${ROOT_DIR}/work/chroot}"
ISO_ROOT="${ISO_ROOT:-${ROOT_DIR}/work/iso-root}"

command -v mksquashfs >/dev/null 2>&1 || { echo "ERROR: mksquashfs missing." >&2; exit 1; }

echo "[DARKOS Live] Preparing ISO staging directory: ${ISO_ROOT}"
rm -rf "${ISO_ROOT}"
mkdir -p "${ISO_ROOT}/live" "${ISO_ROOT}/boot/grub/themes/darkos" "${ISO_ROOT}/isolinux"

# Locate 32-bit kernel & initramfs inside chroot
VMLINUZ="$(find "${CHROOT_DIR}/boot" -maxdepth 1 -name 'vmlinuz-*' | sort -V | tail -n1)"
INITRD="$(find "${CHROOT_DIR}/boot" -maxdepth 1 -name 'initrd.img-*' | sort -V | tail -n1)"

if [[ -z "${VMLINUZ}" ]]; then
  echo "ERROR: Kernel (vmlinuz-*) missing inside ${CHROOT_DIR}/boot." >&2
  exit 1
fi
if [[ -z "${INITRD}" ]]; then
  echo "ERROR: initrd.img-* missing inside ${CHROOT_DIR}/boot." >&2
  exit 1
fi

echo "[DARKOS Live] Copying kernel: $(basename "${VMLINUZ}")"
cp "${VMLINUZ}" "${ISO_ROOT}/live/vmlinuz"
cp "${INITRD}" "${ISO_ROOT}/live/initrd.img"

# Install Live USB autostart launcher for graphical installer when darkos.mode=install
mkdir -p "${CHROOT_DIR}/etc/xdg/autostart"
cp "${SCRIPT_DIR}/autostart/darkos-live.desktop" "${CHROOT_DIR}/etc/xdg/autostart/darkos-live.desktop"

echo "[DARKOS Live] Compressing root filesystem with SquashFS (xz, tuned for 32-bit RAM decompression)..."
mksquashfs "${CHROOT_DIR}" "${ISO_ROOT}/live/filesystem.squashfs" \
  -comp xz \
  -Xbcj x86 \
  -b 512K \
  -e boot/vmlinuz-* boot/initrd.img-* tmp/* var/cache/apt/archives/*.deb

# Copy GRUB2 & ISOLINUX configurations
cp "${ROOT_DIR}/boot/grub/grub.cfg" "${ISO_ROOT}/boot/grub/grub.cfg"
cp -a "${ROOT_DIR}/boot/grub/themes/darkos/"* "${ISO_ROOT}/boot/grub/themes/darkos/"
cp "${ROOT_DIR}/boot/isolinux/isolinux.cfg" "${ISO_ROOT}/isolinux/isolinux.cfg"

# Copy wallpaper as boot splash backdrop if ImageMagick is available
if command -v convert >/dev/null 2>&1 && [[ -f "${ROOT_DIR}/branding/assets/darkos-wallpaper.png" ]]; then
  convert "${ROOT_DIR}/branding/assets/darkos-wallpaper.png" -resize 1024x768^ -gravity center -extent 1024x768 -modulate 65,100,100 "${ISO_ROOT}/boot/grub/themes/darkos/background.png" || true
  convert "${ROOT_DIR}/branding/assets/darkos-wallpaper.png" -resize 640x480^ -gravity center -extent 640x480 -modulate 65,100,100 "${ISO_ROOT}/isolinux/splash.png" || true
fi

echo "[DARKOS Live] Live filesystem.squashfs ready."
ls -lh "${ISO_ROOT}/live/"
