#!/usr/bin/env bash
# DARKOS X86 Login-Time Visual & Wi-Fi Enforcement Script
# Guarantees the custom wallpaper, dark Obsidian/Gold/Red theme, round Start logo,
# and active built-in Wi-Fi are applied regardless of monitor/connector name.
set -euo pipefail

WALLPAPER="/usr/share/backgrounds/darkos/wallpaper.png"
START_LOGO="/usr/share/pixmaps/darkos-start-logo.png"

# Force GTK / XFCE dark Obsidian theme (prevents white popup menus)
if command -v xfconf-query >/dev/null 2>&1; then
  xfconf-query -c xsettings -p /Net/ThemeName -n -t string -s "DARKOS-Obsidian" 2>/dev/null || true
  xfconf-query -c xsettings -p /Net/IconThemeName -n -t string -s "Adwaita" 2>/dev/null || true
  xfconf-query -c xsettings -p /Gtk/FontName -n -t string -s "Noto Sans 10" 2>/dev/null || true
  xfconf-query -c xfwm4 -p /general/use_compositing -n -t bool -s false 2>/dev/null || true

  # Wait briefly for xfdesktop to register connected display properties
  sleep 2
  if [[ -f "${WALLPAPER}" ]]; then
    while IFS= read -r prop; do
      [[ -z "${prop}" ]] && continue
      xfconf-query -c xfce4-desktop -p "${prop}" -s "${WALLPAPER}" 2>/dev/null || true
    done < <(xfconf-query -c xfce4-desktop -l 2>/dev/null | grep -E 'last-image$|image-path$' || true)
    xfconf-query -c xfce4-desktop -p /backdrop/screen0/monitor0/workspace0/last-image -n -t string -s "${WALLPAPER}" 2>/dev/null || true
    xfconf-query -c xfce4-desktop -p /backdrop/screen0/monitor0/workspace0/image-style -n -t int -s 5 2>/dev/null || true
    xfconf-query -c xfce4-desktop -p /backdrop/screen0/monitorLVDS-1/workspace0/last-image -n -t string -s "${WALLPAPER}" 2>/dev/null || true
    xfconf-query -c xfce4-desktop -p /backdrop/screen0/monitorLVDS1/workspace0/last-image -n -t string -s "${WALLPAPER}" 2>/dev/null || true
  fi

  # Force round Start Menu icon on Whisker Menu plugin-1
  if [[ -f "${START_LOGO}" ]]; then
    xfconf-query -c xfce4-panel -p /plugins/plugin-1/button-icon -n -t string -s "${START_LOGO}" 2>/dev/null || true
    xfconf-query -c xfce4-panel -p /plugins/plugin-1/button-title -n -t string -s "DARKOS" 2>/dev/null || true
    xfconf-query -c xfce4-panel -p /plugins/plugin-1/show-button-title -n -t bool -s true 2>/dev/null || true
  fi
fi

# Ensure wireless radio is unblocked in user session
if command -v rfkill >/dev/null 2>&1; then
  rfkill unblock wifi 2>/dev/null || true
fi
if command -v nmcli >/dev/null 2>&1; then
  nmcli radio wifi on 2>/dev/null || true
fi
