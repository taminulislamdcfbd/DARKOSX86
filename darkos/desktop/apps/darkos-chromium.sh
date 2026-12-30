#!/usr/bin/env bash
# DARKOS 11 Native 32-bit Chromium Launcher (Gmail / Google / YouTube Compatible)
# Tuned for HP Compaq nx7300 (Intel 945GM / GMA 950, 3 GB RAM, Broadcom/Intel Wi-Fi).
set -euo pipefail

LOG_FILE="/tmp/darkos-chromium.log"

# Prevent global software GLX override from deadlocking Chromium's X11 compositor
unset LIBGL_ALWAYS_SOFTWARE

# Silently fix broken fe80:: IPv6 DNS, MTU=1400 & loopback IPv6 before launch
if [[ -x /usr/local/sbin/darkos-net-autoheal ]]; then
  sudo -n /usr/local/sbin/darkos-net-autoheal >/dev/null 2>&1 || true
fi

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

EXTRA_FLAGS=()
# Only disable /dev/shm when it is genuinely too small (< 256 MB)
SHM_KB="$(df -k /dev/shm 2>/dev/null | awk 'NR==2{print $2}' || echo 0)"
if [[ "${SHM_KB}" =~ ^[0-9]+$ && "${SHM_KB}" -gt 0 && "${SHM_KB}" -lt 262144 ]]; then
  EXTRA_FLAGS+=(--disable-dev-shm-usage)
fi

if command -v chromium >/dev/null 2>&1; then
  {
    echo "=== DARKOS Chromium launch $(date -u '+%Y-%m-%d %H:%M:%S UTC') (shm=${SHM_KB}KB) ==="
  } >>"${LOG_FILE}" 2>/dev/null || true
  exec chromium \
    --ozone-platform=x11 \
    --disable-gpu \
    --disable-gpu-sandbox \
    --disable-quic \
    --disable-smooth-scrolling \
    --disable-features=Vulkan,WebGPU,AsyncDns,HardwareMediaKeyHandling,MediaRouter,VaapiVideoDecoder \
    --password-store=basic \
    --no-first-run \
    --no-default-browser-check \
    --disable-background-networking \
    --disable-sync-preferences \
    "${EXTRA_FLAGS[@]}" \
    "$@" >>"${LOG_FILE}" 2>&1
elif command -v firefox-esr >/dev/null 2>&1; then
  export MOZ_DISABLE_GPU_SANDBOX=1
  exec firefox-esr "$@"
else
  exec netsurf-gtk "lite.duckduckgo.com/lite/"
fi
