#!/usr/bin/env bash
# NetworkManager dispatcher hook: permanently eliminates fe80:: IPv6 DNS stalls,
# enforces MTU=1400 on wireless interfaces, and guarantees fast IPv4 DNS.
IFACE="${1:-}"
ACTION="${2:-}"

case "${ACTION}" in
  up|dhcp4-change|connectivity-change|reapply)
    ;;
  *)
    exit 0
    ;;
esac

if [[ -x /usr/local/sbin/darkos-net-autoheal ]]; then
  /usr/local/sbin/darkos-net-autoheal "${IFACE}" >/dev/null 2>&1 || true
  exit 0
fi

# Fallback inline tuning if autoheal helper is unavailable
sysctl -w net.ipv6.conf.all.disable_ipv6=1 >/dev/null 2>&1 || true
sysctl -w net.ipv6.conf.default.disable_ipv6=1 >/dev/null 2>&1 || true
sysctl -w net.ipv4.tcp_mtu_probing=1 >/dev/null 2>&1 || true
if [[ "${IFACE}" == wl* ]]; then
  sysctl -w "net.ipv6.conf.${IFACE}.disable_ipv6=1" >/dev/null 2>&1 || true
  ip link set dev "${IFACE}" mtu 1400 >/dev/null 2>&1 || true
fi
if [[ ! -f /etc/resolv.conf ]] || grep -Eq '^nameserver[[:space:]]+fe80:' /etc/resolv.conf || ! grep -q '^nameserver ' /etc/resolv.conf; then
  cat >/etc/resolv.conf <<EOF
nameserver 1.1.1.1
nameserver 8.8.8.8
nameserver 9.9.9.9
options timeout:2 attempts:2 single-request-reopen
EOF
fi
