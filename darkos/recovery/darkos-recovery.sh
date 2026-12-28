#!/usr/bin/env bash
# DARKOS X86 Stage 17: Interactive Recovery & Maintenance Utility
set -euo pipefail

if [[ "${EUID}" -ne 0 ]]; then
  echo "Run recovery tools as root: sudo darkos-recovery" >&2
  exit 1
fi

while true; do
  clear || true
  echo "============================================================"
  echo "  DARKOS X86 RECOVERY SYSTEM  (32-bit Legacy BIOS)"
  echo "============================================================"
  echo "  1) Inspect recent system & boot error logs (journalctl)"
  echo "  2) Repair broken APT/dpkg packages"
  echo "  3) Check filesystem integrity (fsck -n read-only preview)"
  echo "  4) Reinstall GRUB2 Legacy BIOS bootloader to MBR"
  echo "  5) Backup /home directory to archive"
  echo "  6) Show disk layout (lsblk) & memory status"
  echo "  7) Open root maintenance shell"
  echo "  0) Exit recovery menu"
  echo "------------------------------------------------------------"
  read -r -p "Select option: " choice

  case "${choice}" in
    1)
      journalctl -p err -n 60 --no-pager || true
      read -r -p "Press Enter to continue..." _
      ;;
    2)
      dpkg --configure -a || true
      apt-get -f install -y || true
      read -r -p "Press Enter to continue..." _
      ;;
    3)
      lsblk -o NAME,SIZE,FSTYPE,MOUNTPOINT
      read -r -p "Enter unmounted partition to check (e.g. /dev/sda1): " part
      if [[ -b "${part}" ]]; then
        fsck -n "${part}" || true
      else
        echo "Invalid block device."
      fi
      read -r -p "Press Enter to continue..." _
      ;;
    4)
      lsblk -d -o NAME,SIZE,MODEL,TRAN
      read -r -p "Enter target disk MBR (e.g. /dev/sda): " disk
      if [[ -b "${disk}" ]]; then
        read -r -p "Type 'GRUB ${disk}' to confirm bootloader install: " ok
        if [[ "${ok}" == "GRUB ${disk}" ]]; then
          grub-install --target=i386-pc --recheck "${disk}"
          update-grub
        fi
      fi
      read -r -p "Press Enter to continue..." _
      ;;
    5)
      /usr/local/bin/darkos-backup || true
      read -r -p "Press Enter to continue..." _
      ;;
    6)
      lsblk -o NAME,SIZE,FSTYPE,LABEL,MOUNTPOINT
      echo ""
      free -h
      read -r -p "Press Enter to continue..." _
      ;;
    7)
      /bin/bash
      ;;
    0)
      exit 0
      ;;
    *)
      echo "Invalid choice."
      sleep 1
      ;;
  esac
done
