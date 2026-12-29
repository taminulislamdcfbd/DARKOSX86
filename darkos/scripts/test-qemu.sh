#!/usr/bin/env bash
# DARKOS X86 QEMU Boot Test Script (Emulates HP Compaq nx7300 3 GB RAM Legacy BIOS)
set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
ROOT_DIR="$(cd "${SCRIPT_DIR}/.." && pwd)"
ISO_PATH="${1:-${ROOT_DIR}/out/DARKOS-X86.iso}"
RAM_MB="${RAM_MB:-3072}"
DISK_IMG="${DISK_IMG:-${ROOT_DIR}/work/darkos-test-disk.qcow2}"

if [[ ! -f "${ISO_PATH}" ]]; then
  echo "ERROR: ISO not found at ${ISO_PATH}. Build it first with sudo ./scripts/build-iso.sh" >&2
  exit 1
fi

QEMU_BIN=""
for bin in qemu-system-i386 qemu-system-x86_64; do
  if command -v "${bin}" >/dev/null 2>&1; then
    QEMU_BIN="${bin}"
    break
  fi
done
if [[ -z "${QEMU_BIN}" ]]; then
  echo "ERROR: Neither qemu-system-i386 nor qemu-system-x86_64 is installed." >&2
  exit 1
fi

mkdir -p "$(dirname "${DISK_IMG}")"
if [[ ! -f "${DISK_IMG}" ]]; then
  qemu-img create -f qcow2 "${DISK_IMG}" 16G
fi

echo "[DARKOS QEMU] Booting ${ISO_PATH} with ${RAM_MB} MB RAM..."
exec "${QEMU_BIN}" \
  -m "${RAM_MB}" \
  -smp 2 \
  -boot d \
  -cdrom "${ISO_PATH}" \
  -drive "file=${DISK_IMG},format=qcow2,if=ide" \
  -vga std \
  -net nic,model=e1000 \
  -net user \
  -usb -device usb-tablet \
  -name "DARKOS X86 Test (HP Compaq nx7300 profile)"
