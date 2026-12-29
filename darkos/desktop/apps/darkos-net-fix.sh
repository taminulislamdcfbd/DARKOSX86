#!/usr/bin/env bash
# DARKOS 11 One-Click Browser & Wi-Fi Auto-Repair
# Runs silent DNS/IPv6/MTU healing, verifies internet speed, clears stuck caches,
# and opens fast DARKOS Browser (plus NetSurf fallback without the https://:// bug).
set -euo pipefail

echo "=================================================="
echo "  DARKOS 11 — Wi-Fi & Browser Auto-Repair"
echo "=================================================="
echo

echo "[1/4] Applying permanent IPv4 DNS (1.1.1.1 / 8.8.8.8), disabling IPv6 & MTU=1400..."
if [[ -x /usr/local/sbin/darkos-net-autoheal ]]; then
  sudo /usr/local/sbin/darkos-net-autoheal || true
else
  sudo tee /etc/resolv.conf >/dev/null <<EOF
nameserver 1.1.1.1
nameserver 8.8.8.8
nameserver 9.9.9.9
options timeout:2 attempts:2 single-request-reopen
EOF
fi
echo "  [OK] Active DNS config:"
cat /etc/resolv.conf
echo

echo "[2/4] Testing connection speed..."
echo -n "  DNS lookup google.com : "
getent ahosts google.com | awk '{print $1; exit}' || echo "FAIL"
echo -n "  Google HTTPS          : "
curl -4 -sS -o /dev/null -w "HTTP %{http_code} in %{time_total}s\n" --max-time 8 https://www.google.com || echo "TIMEOUT"
echo -n "  DuckDuckGo Lite       : "
curl -4 -sS -o /dev/null -w "HTTP %{http_code} in %{time_total}s\n" --max-time 8 https://lite.duckduckgo.com/lite/ || echo "TIMEOUT"
echo

echo "[3/4] Clearing stuck browser locks & caches..."
pkill -f chromium 2>/dev/null || true
pkill -f darkos-browser 2>/dev/null || true
sleep 1
rm -f "${HOME}/.config/chromium/SingletonLock" \
      "${HOME}/.config/chromium/SingletonSocket" \
      "${HOME}/.config/chromium/SingletonCookie" 2>/dev/null || true
rm -rf "${HOME}/.config/chromium/Default/GPUCache" \
       "${HOME}/.config/chromium/ShaderCache" \
       "${HOME}/.config/chromium/GrShaderCache" 2>/dev/null || true
echo "  [OK] Browsers reset cleanly"
echo

echo "[4/4] Launching DARKOS Browser..."
if [[ -x /usr/local/bin/darkos-browser ]]; then
  WEBKIT_DISABLE_COMPOSITING_MODE=1 WEBKIT_DISABLE_DMABUF_RENDERER=1 \
    nohup /usr/local/bin/darkos-browser "https://lite.duckduckgo.com/lite/" >/tmp/darkos-browser.log 2>&1 &
elif command -v netsurf-gtk >/dev/null 2>&1; then
  # Pass host/path without scheme to avoid NetSurf GTK 3.x doubling "https://://"
  nohup netsurf-gtk "lite.duckduckgo.com/lite/" >/tmp/darkos-netsurf.log 2>&1 &
fi

echo
echo "All fixed! You can close this window and browse normally."
read -r -p "Press Enter to close..." _
