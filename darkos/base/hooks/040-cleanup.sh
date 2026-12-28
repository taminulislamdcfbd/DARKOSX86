#!/usr/bin/env bash
set -euo pipefail

# Clean package caches and temporary build files to minimize ISO size
apt-get autoremove --purge -y
apt-get clean
rm -rf /var/lib/apt/lists/* /tmp/darkos-build /tmp/* /var/tmp/*
rm -f /etc/machine-id
touch /etc/machine-id
truncate -s 0 /var/log/*.log 2>/dev/null || true
