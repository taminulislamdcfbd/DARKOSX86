#!/usr/bin/env bash
# DARKOS X86 Stage 4: Build Base Debian 12 Bookworm 32-bit (i386) Root Filesystem
set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
ROOT_DIR="$(cd "${SCRIPT_DIR}/.." && pwd)"
# shellcheck source=../config/architecture.conf
source "${ROOT_DIR}/config/architecture.conf"

CHROOT_DIR="${CHROOT_DIR:-${ROOT_DIR}/work/chroot}"

if [[ "${EUID}" -ne 0 ]]; then
  echo "ERROR: build-base.sh must run as root (sudo)." >&2
  exit 1
fi

for tool in debootstrap chroot mount umount; do
  command -v "${tool}" >/dev/null 2>&1 || { echo "ERROR: Missing ${tool}" >&2; exit 1; }
done

echo "[DARKOS Base] Bootstrapping ${BASE_DISTRO} ${BASE_SUITE} (${DARKOS_ARCH}) into ${CHROOT_DIR}..."
mkdir -p "${CHROOT_DIR}"

if [[ ! -f "${CHROOT_DIR}/etc/debian_version" ]]; then
  debootstrap \
    --arch="${DARKOS_ARCH}" \
    --variant=minbase \
    --components="${BASE_COMPONENTS// /,}" \
    --include="apt-transport-https,ca-certificates,gnupg,curl,systemd-sysv" \
    "${BASE_SUITE}" \
    "${CHROOT_DIR}" \
    "${BASE_MIRROR}"
else
  echo "[DARKOS Base] Existing chroot found; continuing configuration hooks."
fi

# Bind virtual filesystems for chroot package installation
mount_chroot() {
  mount --bind /dev "${CHROOT_DIR}/dev" || true
  mount --bind /dev/pts "${CHROOT_DIR}/dev/pts" || true
  mount -t proc proc "${CHROOT_DIR}/proc" || true
  mount -t sysfs sysfs "${CHROOT_DIR}/sys" || true
}
umount_chroot() {
  umount -lf "${CHROOT_DIR}/dev/pts" 2>/dev/null || true
  umount -lf "${CHROOT_DIR}/dev" 2>/dev/null || true
  umount -lf "${CHROOT_DIR}/proc" 2>/dev/null || true
  umount -lf "${CHROOT_DIR}/sys" 2>/dev/null || true
}
trap umount_chroot EXIT
mount_chroot

# Ensure DNS resolution works inside chroot on CI runners (e.g. GitHub Actions)
cp -L /etc/resolv.conf "${CHROOT_DIR}/etc/resolv.conf" || true

# Copy repository files needed inside chroot
mkdir -p "${CHROOT_DIR}/tmp/darkos-build"
cp -a "${ROOT_DIR}/config" "${ROOT_DIR}/boot" "${ROOT_DIR}/desktop" "${ROOT_DIR}/drivers" \
      "${ROOT_DIR}/installer" "${ROOT_DIR}/optimization" "${ROOT_DIR}/recovery" \
      "${ROOT_DIR}/branding" "${ROOT_DIR}/kernel" "${ROOT_DIR}/base" \
      "${CHROOT_DIR}/tmp/darkos-build/"

# Execute ordered configuration hooks
for hook in \
  "${SCRIPT_DIR}/hooks/010-setup-repos.sh" \
  "${SCRIPT_DIR}/hooks/020-configure-system.sh" \
  "${SCRIPT_DIR}/hooks/030-install-packages.sh" \
  "${SCRIPT_DIR}/hooks/040-cleanup.sh"; do
  cp "${hook}" "${CHROOT_DIR}/tmp/darkos-build/current-hook.sh"
  chmod +x "${CHROOT_DIR}/tmp/darkos-build/current-hook.sh"
  echo "[DARKOS Base] Running hook: $(basename "${hook}")"
  chroot "${CHROOT_DIR}" /usr/bin/env \
    DEBIAN_FRONTEND=noninteractive \
    DARKOS_KERNEL_PKG="${DARKOS_KERNEL_PKG}" \
    BASE_SUITE="${BASE_SUITE}" \
    BASE_MIRROR="${BASE_MIRROR}" \
    BASE_SECURITY_MIRROR="${BASE_SECURITY_MIRROR}" \
    BASE_COMPONENTS="${BASE_COMPONENTS}" \
    LIVE_HOSTNAME="${LIVE_HOSTNAME}" \
    LIVE_USERNAME="${LIVE_USERNAME}" \
    LIVE_USER_GROUPS="${LIVE_USER_GROUPS}" \
    /tmp/darkos-build/current-hook.sh
done

echo "[DARKOS Base] Base i386 rootfs built cleanly at ${CHROOT_DIR}."
