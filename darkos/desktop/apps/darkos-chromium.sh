#!/usr/bin/env bash
# DARKOS X86 Native 32-bit Chromium Launcher (Gmail / Google Account Compatible)
# Tuned for Intel GMA 950 & 3 GB RAM on HP Compaq nx7300.
set -euo pipefail

if command -v chromium >/dev/null 2>&1; then
  exec chromium \
    --disable-gpu-compositing \
    --disable-smooth-scrolling \
    --no-first-run \
    --password-store=basic \
    "$@"
elif command -v firefox-esr >/dev/null 2>&1; then
  exec firefox-esr "$@"
else
  exec netsurf-gtk "$@"
fi
