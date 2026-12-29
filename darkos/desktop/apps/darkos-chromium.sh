#!/usr/bin/env bash
# DARKOS X86 Native 32-bit Chromium Launcher (Gmail / Google / YouTube Compatible)
# Tuned for HP Compaq nx7300 (Intel 945GM / GMA 950, 3 GB RAM, Broadcom/Intel Wi-Fi).
#
# IMPORTANT: Do NOT combine --disable-gpu-compositing with LIBGL_ALWAYS_SOFTWARE=1
# or aggressive --js-flags heap caps — on Debian 12 i386 Chromium that causes a
# solid dark/blank viewport with an infinite loading spinner.
set -euo pipefail

# Prevent global software GLX override from deadlocking Chromium's X11 compositor
unset LIBGL_ALWAYS_SOFTWARE

# Clear stale lock files left behind after an unclean shutdown/crash
CHROME_PROFILE="${HOME}/.config/chromium"
if [[ -d "${CHROME_PROFILE}" ]]; then
  if ! pgrep -x chromium >/dev/null 2>&1; then
    for lockf in SingletonLock SingletonSocket SingletonCookie; do
      rm -f "${CHROME_PROFILE}/${lockf}" 2>/dev/null || true
    done
  fi
fi

# Clean GPU shader cache automatically if a previous run left corrupt entries
if [[ -f "${CHROME_PROFILE}/.darkos-reset-gpu" ]]; then
  rm -rf "${CHROME_PROFILE}/Default/GPUCache" "${CHROME_PROFILE}/ShaderCache" "${CHROME_PROFILE}/GrShaderCache" 2>/dev/null || true
  rm -f "${CHROME_PROFILE}/.darkos-reset-gpu" 2>/dev/null || true
fi

if command -v chromium >/dev/null 2>&1; then
  exec chromium \
    --disable-gpu \
    --disable-gpu-sandbox \
    --disable-quic \
    --disable-smooth-scrolling \
    --disable-features=Vulkan,WebGPU,AsyncDns,HardwareMediaKeyHandling,MediaRouter \
    --password-store=basic \
    --no-first-run \
    --no-default-browser-check \
    --disable-background-networking \
    --disable-sync-preferences \
    "$@"
elif command -v firefox-esr >/dev/null 2>&1; then
  export MOZ_DISABLE_GPU_SANDBOX=1
  exec firefox-esr "$@"
else
  exec netsurf-gtk "$@"
fi
