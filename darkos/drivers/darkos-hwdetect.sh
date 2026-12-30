#!/usr/bin/env bash
# DARKOS X86 Boot-Time Hardware Detection & Automatic Built-In Wi-Fi Activation
set -euo pipefail

LOG_FILE="/var/log/darkos-hwdetect.log"
{
  echo "=== DARKOS Hardware Detection ($(date -u '+%Y-%m-%d %H:%M:%S UTC')) ==="
  DMI_PRODUCT="$(cat /sys/class/dmi/id/product_name 2>/dev/null || echo 'Unknown')"
  echo "System Product: ${DMI_PRODUCT}"
  echo "Architecture  : $(uname -m)"
  echo "Kernel        : $(uname -r)"

  # Always unblock software Wi-Fi kill switches so built-in Wi-Fi starts active like Windows
  if command -v rfkill >/dev/null 2>&1; then
    rfkill unblock wifi 2>/dev/null || true
    rfkill unblock all 2>/dev/null || true
  fi

  if command -v lspci >/dev/null 2>&1; then
    echo "--- Detected PCI Devices ---"
    lspci -nn | grep -E 'VGA|Audio|Ethernet|Network|SATA|IDE|USB' || true

    # Broadcom BCM43xx Wi-Fi (BCM4311 14e4:4311, BCM4312, BCM4318, etc.)
    if lspci -nn | grep -qi '14e4:43'; then
      echo "INFO: Broadcom wireless card detected — loading b43/ssb modules."
      modprobe ssb 2>/dev/null || true
      modprobe b43 2>/dev/null || true
      if [[ ! -d /lib/firmware/b43 ]]; then
        echo "WARN: /lib/firmware/b43 not present; run: sudo apt-get install -y firmware-b43-installer"
      fi
    fi

    # Intel PRO/Wireless 3945ABG / 4965 / Wi-Fi Link
    if lspci -nn | grep -qi '8086:4222\|8086:4227\|8086:4229\|8086:4230'; then
      echo "INFO: Intel PRO/Wireless detected — loading iwl3945/iwlwifi."
      modprobe iwl3945 2>/dev/null || true
      modprobe iwlwifi 2>/dev/null || true
    fi
  fi

  # Ensure core nx7300 laptop modules are loaded when supported
  for mod in hp_wmi coretemp battery ac thermal snd_hda_intel psmouse tg3; do
    modprobe "${mod}" 2>/dev/null || true
  done

  # Re-apply rfkill unblock and trigger NetworkManager wifi rescan if available
  if command -v rfkill >/dev/null 2>&1; then
    rfkill unblock wifi 2>/dev/null || true
  fi
  if command -v nmcli >/dev/null 2>&1; then
    nmcli radio wifi on 2>/dev/null || true
    nmcli device wifi rescan 2>/dev/null || true
  fi

  # Prevent large TLS/JS bundles (e.g. YouTube) and fe80:: IPv6 DNS from stalling browsers
  # Keep loopback (lo) IPv6 enabled so browser IPC/D-Bus never hang.
  sysctl -w net.ipv6.conf.lo.disable_ipv6=0 >/dev/null 2>&1 || true
  sysctl -w net.ipv6.conf.default.disable_ipv6=1 >/dev/null 2>&1 || true
  sysctl -w net.ipv4.tcp_mtu_probing=1 >/dev/null 2>&1 || true
  if command -v ip >/dev/null 2>&1; then
    while IFS= read -r wiface; do
      [[ -z "${wiface}" ]] && continue
      sysctl -w "net.ipv6.conf.${wiface}.disable_ipv6=1" >/dev/null 2>&1 || true
      ip link set dev "${wiface}" mtu 1400 2>/dev/null || true
      echo "INFO: Set wireless interface ${wiface} MTU=1400 and disabled IPv6"
    done < <(ip -o link show | awk -F': ' '/wl/{print $2}' || true)
  fi
  if [[ -x /usr/local/sbin/darkos-net-autoheal ]]; then
    /usr/local/sbin/darkos-net-autoheal || true
  elif [[ -f /etc/resolv.conf ]]; then
    sed -i '/^nameserver[[:space:]]\+fe80:/d' /etc/resolv.conf 2>/dev/null || true
    grep -q '^options ' /etc/resolv.conf 2>/dev/null || echo 'options timeout:2 attempts:2 single-request-reopen' >>/etc/resolv.conf
  fi
} >>"${LOG_FILE}" 2>&1
