#!/usr/bin/env bash
# DARKOS X86 Kernel Build Script (Stage 2)
# Compiles a custom 32-bit i686 Linux 6.1 LTS Debian kernel package (.deb).
# Requires an external Linux build host with gcc (i686 cross or native), make, bison, flex, libssl-dev, libelf-dev, bc.
set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
ROOT_DIR="$(cd "${SCRIPT_DIR}/.." && pwd)"
KERNEL_VERSION="${KERNEL_VERSION:-6.1.124}"
KERNEL_TARBALL="linux-${KERNEL_VERSION}.tar.xz"
KERNEL_URL="https://cdn.kernel.org/pub/linux/kernel/v6.x/${KERNEL_TARBALL}"
WORK_DIR="${WORK_DIR:-${ROOT_DIR}/work/kernel}"
OUTPUT_DIR="${OUTPUT_DIR:-${ROOT_DIR}/work/debs}"

mkdir -p "${WORK_DIR}" "${OUTPUT_DIR}"

echo "[DARKOS Kernel] Target: x86 32-bit (i686) | Linux ${KERNEL_VERSION}"

# Verify required build tools
for tool in make gcc bison flex bc tar xz dpkg-deb; do
  if ! command -v "${tool}" >/dev/null 2>&1; then
    echo "ERROR: Required build tool '${tool}' is missing." >&2
    exit 1
  fi
done

HOST_ARCH="$(uname -m)"
if [[ "${HOST_ARCH}" == "x86_64" ]]; then
  echo "[DARKOS Kernel] Detected x86_64 host; using ARCH=i386 compiler flags."
  export ARCH=i386
  if command -v i686-linux-gnu-gcc >/dev/null 2>&1; then
    export CROSS_COMPILE=i686-linux-gnu-
  else
    echo "NOTE: Using host gcc with -m32 (ensure gcc-multilib libc6-dev-i386 installed)."
  fi
else
  export ARCH=i386
fi

if [[ ! -f "${WORK_DIR}/${KERNEL_TARBALL}" ]]; then
  echo "[DARKOS Kernel] Downloading ${KERNEL_URL}..."
  curl -fL --retry 3 -o "${WORK_DIR}/${KERNEL_TARBALL}" "${KERNEL_URL}"
fi

if [[ ! -d "${WORK_DIR}/linux-${KERNEL_VERSION}" ]]; then
  echo "[DARKOS Kernel] Extracting source..."
  tar -xf "${WORK_DIR}/${KERNEL_TARBALL}" -C "${WORK_DIR}"
fi

cd "${WORK_DIR}/linux-${KERNEL_VERSION}"

echo "[DARKOS Kernel] Merging i386_defconfig with DARKOS i686 fragment..."
make ARCH=i386 i386_defconfig
./scripts/kconfig/merge_config.sh -m .config "${SCRIPT_DIR}/darkos-i686.config"
make ARCH=i386 olddefconfig

NPROC="$(nproc 2>/dev/null || echo 2)"
echo "[DARKOS Kernel] Building Debian kernel package with ${NPROC} jobs..."
make -j"${NPROC}" ARCH=i386 LOCALVERSION=-darkos-i686 KDEB_PKGVERSION=1.0darkos1 bindeb-pkg

mv -f "${WORK_DIR}"/linux-*-darkos-i686*.deb "${OUTPUT_DIR}/"
echo "[DARKOS Kernel] Success. Output packages placed in: ${OUTPUT_DIR}"
ls -lh "${OUTPUT_DIR}"/linux-*-darkos-i686*.deb
