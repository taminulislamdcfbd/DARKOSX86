#!/usr/bin/env bash
# DARKOS 11 Silent Network Auto-Heal
# Runs automatically at boot, Wi-Fi connect, desktop login, and browser startup.
# Eliminates fe80:: IPv6 DNS hangs, forces fast IPv4 DNS & MTU=1400 — ZERO typing needed.
set -euo pipefail

TARGET_IFACE="${1:-}"

sysctl -w net.ipv6.conf.all.disable_ipv6=1 >/dev/null 2>&1 || true
sysctl -w net.ipv6.conf.default.disable_ipv6=1 >/dev/null 2>&1 || true
sysctl -w net.ipv4.tcp_mtu_probing=1 >/dev/null 2>&1 || true

# Tune wireless interface(s)
if command -v ip >/dev/null 2>&1; then
  while IFS= read -r wiface; do
    [[ -z "${wiface}" ]] && continue
    [[ -n "${TARGET_IFACE}" && "${TARGET_IFACE}" == wl* && "${wiface}" != "${TARGET_IFACE}" ]] && continue
    sysctl -w "net.ipv6.conf.${wiface}.disable_ipv6=1" >/dev/null 2>&1 || true
    ip link set dev "${wiface}" mtu 1400 >/dev/null 2>&1 || true
  done < <(ip -o link show | awk -F': ' '/wl/{print $2}' || true)
fi

# Guarantee clean IPv4-only /etc/resolv.conf (no fe80:: link-local IPv6 DNS)
NEED_RESOLV=0
if [[ ! -f /etc/resolv.conf ]]; then
  NEED_RESOLV=1
elif grep -Eq '^nameserver[[:space:]]+fe80:' /etc/resolv.conf; then
  NEED_RESOLV=1
elif ! grep -Eq '^nameserver[[:space:]]+[0-9]+\.[0-9]+\.[0-9]+\.[0-9]+' /etc/resolv.conf; then
  NEED_RESOLV=1
fi

if [[ "${NEED_RESOLV}" -eq 1 ]]; then
  rm -f /etc/resolv.conf 2>/dev/null || true
  cat >/etc/resolv.conf <<EOF
nameserver 1.1.1.1
nameserver 8.8.8.8
nameserver 9.9.9.9
options timeout:2 attempts:2 single-request-reopen
EOF
  chmod 0644 /etc/resolv.conf 2>/dev/null || true
elif ! grep -q '^options ' /etc/resolv.conf; then
  echo "options timeout:2 attempts:2 single-request-reopen" >>/etc/resolv.conf
fi

# Ensure active NetworkManager Wi-Fi connection profiles stay IPv4-only & MTU=1400
if command -v nmcli >/dev/null 2>&1; then
  while IFS=: read -r cname ctype; do
    [[ -z "${cname}" || "${ctype}" != "802-11-wireless" ]] && continue
    nmcli connection modify "${cname}" \
      ipv6.method disabled \
      ipv4.ignore-auto-dns yes \
      ipv4.dns "1.1.1.1 8.8.8.8" \
      802-11-wireless.mtu 1400 >/dev/null 2>&1 || true
  done < <(nmcli -t -f NAME,TYPE connection show --active 2>/dev/null || true)
fi
