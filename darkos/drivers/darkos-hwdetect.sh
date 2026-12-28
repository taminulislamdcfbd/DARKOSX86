#!/usr/bin/env bash
# DARKOS X86 Boot-Time Hardware Detection & Firmware Advisory Script
set -euo pipefail

LOG_FILE="/var/log/darkos-hwdetect.log"
{
  echo "=== DARKOS Hardware Detection ($(date -u '+%Y-%m-%d %H:%M:%S UTC')) ==="
  DMI_PRODUCT="$(cat /sys/class/dmi/id/product_name 2>/dev/null || echo 'Unknown')"
  echo "System Product: ${DMI_PRODUCT}"
  echo "Architecture  : $(uname -m)"
  echo "Kernel        : $(uname -r)"

  if command -v lspci >/dev/null 2>&1; then
    echo "--- Detected PCI Devices ---"
    lspci -nn | grep -E 'VGA|Audio|Ethernet|Network|SATA|IDE|USB' || true

    # Broadcom BCM4311 advisory (requires external b43 firmware download on first net connection)
    if lspci -nn | grep -qi '14e4:4311'; then
      echo "INFO: Broadcom BCM4311 Wi-Fi detected (module: b43)."
      echo "      If wireless firmware is absent, connect Ethernet and run:"
      echo "      sudo apt-get update && sudo apt-get install -y firmware-b43-installer"
    fi

    # Intel PRO/Wireless 3945ABG check
    if lspci -nn | grep -qi '8086:4222\|8086:4227'; then
      echo "INFO: Intel PRO/Wireless 3945ABG detected (module: iwl3945)."
      modprobe iwl3945 2>/dev/null || true
    fi
  fi

  # Ensure core nx7300 laptop modules are loaded when supported
  for mod in hp_wmi coretemp battery ac thermal snd_hda_intel psmouse; do
    modprobe "${mod}" 2>/dev/null || true
  done
} >>"${LOG_FILE}" 2>&1
