#!/usr/bin/env bash
# DARKOS X86 Safe USB Pendrive Writer
# Writes DARKOS-X86.iso to a removable USB drive with explicit safety checks.
set -euo pipefail

ISO_PATH="${1:-}"
TARGET_DEV="${2:-}"

if [[ -z "${ISO_PATH}" || -z "${TARGET_DEV}" ]]; then
  echo "Usage: sudo $0 <path-to-DARKOS-X86.iso> /dev/sdX" >&2
  echo "Available removable disks:"
  lsblk -d -o NAME,SIZE,TRAN,RM,MODEL | awk 'NR==1 || $4==1'
  exit 1
fi

if [[ "${EUID}" -ne 0 ]]; then
  echo "ERROR: Must run as root (sudo)." >&2
  exit 1
fi

[[ -f "${ISO_PATH}" ]] || { echo "ERROR: ISO not found: ${ISO_PATH}" >&2; exit 1; }
[[ -b "${TARGET_DEV}" ]] || { echo "ERROR: Not a block device: ${TARGET_DEV}" >&2; exit 1; }

# Refuse writing to a partition instead of whole device
TYPE="$(lsblk -no TYPE "${TARGET_DEV}" | head -n1)"
if [[ "${TYPE}" != "disk" ]]; then
  echo "ERROR: Target ${TARGET_DEV} is a ${TYPE}, not a whole disk (e.g. /dev/sdb)." >&2
  exit 1
fi

# Verify device is removable unless DARKOS_ALLOW_NONREMOVABLE=1 is explicitly set
RM_FLAG="$(lsblk -no RM "${TARGET_DEV}" | head -n1 | tr -d ' ')"
if [[ "${RM_FLAG}" != "1" && "${DARKOS_ALLOW_NONREMOVABLE:-0}" != "1" ]]; then
  echo "SAFETY ABORT: ${TARGET_DEV} does not report as removable USB media." >&2
  echo "Inspect with: lsblk -o NAME,SIZE,MODEL,TRAN,RM,MOUNTPOINT" >&2
  exit 1
fi

echo "============================================================"
echo "  DARKOS X86 USB WRITER — DESTRUCTIVE OPERATION WARNING"
echo "  ISO    : ${ISO_PATH}"
echo "  TARGET : ${TARGET_DEV} ($(lsblk -no SIZE,MODEL "${TARGET_DEV}" | head -n1))"
echo "  ALL DATA ON ${TARGET_DEV} WILL BE PERMANENTLY ERASED!"
echo "============================================================"
read -r -p "Type 'ERASE ${TARGET_DEV}' to confirm: " CONFIRM
if [[ "${CONFIRM}" != "ERASE ${TARGET_DEV}" ]]; then
  echo "Aborted by user. No disk was modified."
  exit 0
fi

# Unmount any mounted partitions on target
while read -r part; do
  umount "/dev/${part}" 2>/dev/null || true
done < <(lsblk -ln -o NAME "${TARGET_DEV}" | tail -n +2)

echo "[DARKOS USB] Writing ISO with dd (bs=4M, fsync)..."
dd if="${ISO_PATH}" of="${TARGET_DEV}" bs=4M status=progress conv=fsync
sync
echo "[DARKOS USB] Completed successfully. Safe to remove USB and boot via Legacy BIOS."
