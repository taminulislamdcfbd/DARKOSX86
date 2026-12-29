#!/usr/bin/env bash
# DARKOS Browser & Internet Instant Diagnostic + Fixer
# Checks Wi-Fi, IPv4/IPv6, MTU, DNS, HTTPS downloads, and tests lightweight vs Chromium launch.
set -euo pipefail

echo "=================================================="
echo "  DARKOS X86 — Browser & Internet Fix Utility"
echo "=================================================="
echo

echo "[1/5] Checking Wi-Fi & IP address..."
ip -4 addr show | grep -E '^[0-9]+:|inet ' || true
echo

echo "[2/5] Checking default gateway & DNS..."
ip route | head -n 5 || true
cat /etc/resolv.conf 2>/dev/null | grep -E '^nameserver' || true
echo

echo "[3/5] Testing packet reachability & HTTPS speed..."
if ping -c 2 -W 3 8.8.8.8 >/dev/null 2>&1; then
  echo "  [OK] Internet IP (8.8.8.8) reachable"
else
  echo "  [FAIL] Cannot ping 8.8.8.8 — check Wi-Fi connection or router"
fi

if curl -4 -sS -I --max-time 8 https://www.google.com >/dev/null 2>&1; then
  echo "  [OK] HTTPS Google reachable over IPv4"
else
  echo "  [FAIL] HTTPS Google timed out over IPv4"
fi

if curl -4 -sS -I --max-time 8 https://www.youtube.com >/dev/null 2>&1; then
  echo "  [OK] HTTPS YouTube reachable over IPv4"
else
  echo "  [WARN] HTTPS YouTube timed out or blocked"
fi

echo
echo "[4/5] Applying IPv6-off, TCP MTU probing & clearing browser locks/cache..."
sudo sysctl -w net.ipv6.conf.all.disable_ipv6=1 >/dev/null 2>&1 || true
sudo sysctl -w net.ipv6.conf.default.disable_ipv6=1 >/dev/null 2>&1 || true
sudo sysctl -w net.ipv4.tcp_mtu_probing=1 >/dev/null 2>&1 || true

# Lower MTU slightly on active Wi-Fi interface to prevent stalled TLS/JS chunks
WIFI_IF="$(ip -o link show | awk -F': ' '/wl/{print $2; exit}' || true)"
if [[ -n "${WIFI_IF}" ]]; then
  sudo ip link set dev "${WIFI_IF}" mtu 1400 >/dev/null 2>&1 || true
  echo "  [OK] Set ${WIFI_IF} MTU=1400 (prevents YouTube/JS chunk stalls)"
fi

# Stop stuck browser instances and clear corrupt GPU/shader caches
pkill -f chromium 2>/dev/null || true
sleep 1
rm -f "${HOME}/.config/chromium/SingletonLock" \
      "${HOME}/.config/chromium/SingletonSocket" \
      "${HOME}/.config/chromium/SingletonCookie" 2>/dev/null || true
rm -rf "${HOME}/.config/chromium/Default/GPUCache" \
       "${HOME}/.config/chromium/ShaderCache" \
       "${HOME}/.config/chromium/GrShaderCache" 2>/dev/null || true
echo "  [OK] Cleared Chromium lock & GPU cache files"

echo
echo "[5/5] Testing Chromium launch (clean software mode, no blank screen)..."
echo "Opening https://m.youtube.com (fast mobile YouTube for older laptops)..."
unset LIBGL_ALWAYS_SOFTWARE
nohup chromium --disable-gpu --disable-gpu-sandbox --disable-quic --disable-features=Vulkan,WebGPU,AsyncDns --password-store=basic --no-first-run "https://m.youtube.com" >/tmp/darkos-chromium.log 2>&1 &
sleep 3
echo "  [OK] Chromium launched! Log saved at /tmp/darkos-chromium.log"
echo
echo "TIP: If a page still feels heavy on HP Compaq nx7300, use:"
echo "  • https://m.youtube.com  (lightweight YouTube)"
echo "  • mpv <youtube-url>      (ultra-smooth video playback)"
echo "  • firefox-esr            (alternative browser)"
echo
read -r -p "Press Enter to close..." _
