#!/usr/bin/env bash
# DARKOS X86 Login-Time Visual, Desktop-Trust, Shortcut & Wi-Fi Enforcement Script
# Runs automatically at XFCE session start.
set -euo pipefail

DEFAULT_WALLPAPER="/usr/share/backgrounds/darkos/wallpaper.png"
WALL_CONF="${HOME}/.config/darkos/wallpaper.conf"
START_LOGO="/usr/share/pixmaps/darkos-start-logo.png"

# Read user's saved wallpaper preference if set via Wallpaper Manager
WALLPAPER="${DEFAULT_WALLPAPER}"
WALL_STYLE="5"
if [[ -f "${WALL_CONF}" ]]; then
  saved_wall="$(grep '^WALLPAPER=' "${WALL_CONF}" | cut -d= -f2- || true)"
  saved_style="$(grep '^STYLE=' "${WALL_CONF}" | cut -d= -f2- || true)"
  if [[ -n "${saved_wall}" && -f "${saved_wall}" ]]; then
    WALLPAPER="${saved_wall}"
  fi
  if [[ "${saved_style}" =~ ^[0-5]$ ]]; then
    WALL_STYLE="${saved_style}"
  fi
fi

# 1. Eliminate XFCE "Untrusted application launcher" dialogs on all Desktop icons
if [[ -d "${HOME}/Desktop" ]]; then
  for df in "${HOME}/Desktop/"*.desktop; do
    [[ -f "${df}" ]] || continue
    chmod 755 "${df}" 2>/dev/null || true
    if command -v gio >/dev/null 2>&1; then
      gio set "${df}" metadata::trusted true 2>/dev/null || true
    fi
  done
fi

# 2. Enforce GTK / XFCE dark Obsidian theme (prevents white popup menus)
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
    while IFS= read -r prop; do
      [[ -z "${prop}" ]] && continue
      xfconf-query -c xfce4-desktop -p "${prop}" -s "${WALL_STYLE}" 2>/dev/null || true
    done < <(xfconf-query -c xfce4-desktop -l 2>/dev/null | grep -E 'image-style$' || true)
    for mon in monitor0 monitorLVDS-1 monitorLVDS1 monitorVGA-1; do
      xfconf-query -c xfce4-desktop -p "/backdrop/screen0/${mon}/workspace0/last-image" -n -t string -s "${WALLPAPER}" 2>/dev/null || true
      xfconf-query -c xfce4-desktop -p "/backdrop/screen0/${mon}/workspace0/image-style" -n -t int -s "${WALL_STYLE}" 2>/dev/null || true
    done
  fi

  # Force round Start Menu icon on Whisker Menu plugin-1
  if [[ -f "${START_LOGO}" ]]; then
    xfconf-query -c xfce4-panel -p /plugins/plugin-1/button-icon -n -t string -s "${START_LOGO}" 2>/dev/null || true
    xfconf-query -c xfce4-panel -p /plugins/plugin-1/button-title -n -t string -s "DARKOS" 2>/dev/null || true
    xfconf-query -c xfce4-panel -p /plugins/plugin-1/show-button-title -n -t bool -s true 2>/dev/null || true
  fi
fi

# 3. Map Windows (Super_L) key to open DARKOS Start Menu via xcape
if command -v xcape >/dev/null 2>&1; then
  pkill -x xcape 2>/dev/null || true
  xcape -e 'Super_L=Control_L|Escape' 2>/dev/null || true
fi

# 4. Ensure wireless radio is unblocked in user session
if command -v rfkill >/dev/null 2>&1; then
  rfkill unblock wifi 2>/dev/null || true
fi
if command -v nmcli >/dev/null 2>&1; then
  nmcli radio wifi on 2>/dev/null || true
fi
