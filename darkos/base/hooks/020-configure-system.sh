#!/usr/bin/env bash
set -euo pipefail

# Apply DARKOS identity
cp /tmp/darkos-build/config/darkos-release /etc/os-release
echo "${LIVE_HOSTNAME}" >/etc/hostname
cat >/etc/hosts <<EOF
127.0.0.1   localhost
127.0.1.1   ${LIVE_HOSTNAME}
::1         localhost ip6-localhost ip6-loopback
EOF

# Configure timezone (locale generation runs in hook 030 after locales package is installed)
ln -sf /usr/share/zoneinfo/Asia/Dhaka /etc/localtime
echo "Asia/Dhaka" >/etc/timezone

# Sysctl tuning for 3 GB RAM + hardening
install -D -m 644 /tmp/darkos-build/kernel/sysctl-darkos.conf /etc/sysctl.d/99-darkos.conf

# Install systemd units
install -D -m 644 /tmp/darkos-build/base/systemd/darkos-zram.service /etc/systemd/system/darkos-zram.service
install -D -m 644 /tmp/darkos-build/base/systemd/darkos-hwdetect.service /etc/systemd/system/darkos-hwdetect.service
