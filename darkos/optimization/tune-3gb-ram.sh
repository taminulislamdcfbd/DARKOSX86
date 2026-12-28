#!/usr/bin/env bash
# DARKOS X86 Stage 13: Performance Optimization for 3 GB RAM & Legacy x86 HDD/SSD
set -euo pipefail

SRC="/tmp/darkos-build"

echo "[DARKOS Optimize] Applying ZRAM configuration..."
install -D -m 644 "${SRC}/optimization/zram-generator.conf" /etc/default/zramswap

echo "[DARKOS Optimize] Disabling heavy/unnecessary background services..."
if [[ -f "${SRC}/optimization/disabled-services.list" ]]; then
  while read -r svc; do
    [[ -z "${svc}" || "${svc}" =~ ^# ]] && continue
    systemctl disable "${svc}" 2>/dev/null || true
  done <"${SRC}/optimization/disabled-services.list"
fi

# Configure earlyoom to keep desktop responsive under low RAM pressure
cat >/etc/default/earlyoom <<EOF
EARLYOOM_ARGS="-r 60 -m 6 -s 10 --avoid '(^|/)(init|systemd|Xorg|xfwm4|xfce4-panel|lightdm)$'"
EOF

# Reduce systemd journal disk & RAM footprint
mkdir -p /etc/systemd/journald.conf.d
cat >/etc/systemd/journald.conf.d/darkos-size.conf <<EOF
[Journal]
SystemMaxUse=64M
RuntimeMaxUse=16M
EOF

# Shorten boot timeout on stalled devices
mkdir -p /etc/systemd/system.conf.d
cat >/etc/systemd/system.conf.d/darkos-timeouts.conf <<EOF
[Manager]
DefaultTimeoutStartSec=30s
DefaultTimeoutStopSec=15s
EOF
