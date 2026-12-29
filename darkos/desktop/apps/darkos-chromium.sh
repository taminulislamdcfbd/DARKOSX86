#!/usr/bin/env bash
# DARKOS X86 Native 32-bit Chromium Launcher (Gmail / Google / YouTube Compatible)
# Heavily tuned for Intel GMA 950, 3 GB RAM & legacy Wi-Fi on HP Compaq nx7300.
set -euo pipefail

# Clear stale lock files left behind after an unclean shutdown/crash
CHROME_PROFILE="${HOME}/.config/chromium"
if [[ -d "${CHROME_PROFILE}" ]]; then
  for lockf in SingletonLock SingletonSocket SingletonCookie; do
    if [[ -e "${CHROME_PROFILE}/${lockf}" || -L "${CHROME_PROFILE}/${lockf}" ]]; then
      if ! pgrep -x chromium >/dev/null 2>&1; then
        rm -f "${CHROME_PROFILE}/${lockf}" 2>/dev/null || true
      fi
    fi
  done
fi

if command -v chromium >/dev/null 2>&1; then
  exec chromium \
    --disable-gpu \
    --disable-gpu-compositing \
    --disable-gpu-sandbox \
    --disable-dev-shm-usage \
    --disable-quic \
    --disable-ipv6 \
    --disable-smooth-scrolling \
    --disable-features=Vulkan,UseOzonePlatform,HardwareMediaKeyHandling,WebGPU \
    --renderer-process-limit=2 \
    --js-flags="--max-old-space-size=512" \
    --disk-cache-size=134217728 \
    --password-store=basic \
    --no-first-run \
    --no-default-browser-check \
    --disable-background-networking \
    --disable-sync-preferences \
    "$@"
elif command -v firefox-esr >/dev/null 2>&1; then
  export MOZ_DISABLE_GPU_SANDBOX=1
  export LIBGL_ALWAYS_SOFTWARE=1
  exec firefox-esr "$@"
else
  exec netsurf-gtk "$@"
fi
