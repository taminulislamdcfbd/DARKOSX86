#!/usr/bin/env bash
# DARKOS Telegram Launcher
# Runs native telegram-desktop if installed; otherwise opens Telegram Web K
# in a dedicated, lightweight, persistent-login DARKOS Browser app window.
set -euo pipefail

if command -v telegram-desktop >/dev/null 2>&1; then
  exec telegram-desktop "$@"
fi

if [[ -x /usr/local/bin/darkos-browser ]]; then
  exec /usr/local/bin/darkos-browser --title="DARKOS Telegram" --app="https://web.telegram.org/k/"
fi

exec /usr/local/bin/darkos-chromium --app="https://web.telegram.org/k/"
