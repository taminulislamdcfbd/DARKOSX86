#!/usr/bin/env bash
# DARKOS X86 Stage 15: QEMU Legacy BIOS (32-bit i386) Boot Test Script
set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
ROOT_DIR="$(cd "${SCRIPT_DIR}/.." && pwd)"
ISO_PATH="${1:-${ROOT_DIR}/out/DARKOS-X86.iso}"
TEST_DISK="${TEST_DISK:-${ROOT_DIR}/work/darkos-test-hdd.qcow2}"

if [[ ! -f "${ISO_PATH}" ]]; then
  echo "ERROR: ISO not found at ${ISO_PATH}. Build it first with sudo ./build/build-iso.sh" >&2
  exit 1
fi

command -v qemu-system-i386 >/dev/null 2>&1 || {
  echo "ERROR: qemu-system-i386 is missing. Install with: sudo apt-get install -y qemu-system-x86" >&2
  exit 1
}

if [[ ! -f "${TEST_DISK}" ]]; then
  echo "[DARKOS QEMU] Creating 16 GB virtual test disk: ${TEST_DISK}"
  qemu-img create -f qcow2 "${TEST_DISK}" 16G
fi

echo "[DARKOS QEMU] Booting DARKOS-X86.iso (Legacy BIOS, 3 GB RAM, Intel-compatible i386)..."
exec qemu-system-i386 \
  -m 3072 \
  -smp 2 \
  -boot order=d,menu=on \
  -cdrom "${ISO_PATH}" \
  -hda "${TEST_DISK}" \
  -vga std \
  -net nic,model=e1000 \
  -net user \
  -enable-kvm 2>/dev/null || \
exec qemu-system-i386 \
  -m 3072 \
  -smp 2 \
  -boot order=d,menu=on \
  -cdrom "${ISO_PATH}" \
  -hda "${TEST_DISK}" \
  -vga std \
  -net nic,model=e1000 \
  -net user
