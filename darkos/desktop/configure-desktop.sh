#!/usr/bin/env bash
# DARKOS X86 Stage 7: Unique Obsidian/Gold/Red Desktop, Custom Wallpaper,
# Round Start Menu Logo, Animated Plymouth Boot/Shutdown, Built-in Wi-Fi & Chromium
set -euo pipefail

SRC="/tmp/darkos-build"

echo "[DARKOS Desktop] Installing custom Captain X DarkRoot / DARKOS branding assets..."
install -D -m 644 "${SRC}/branding/assets/darkos-wallpaper.png" /usr/share/backgrounds/darkos/wallpaper.png
install -D -m 644 "${SRC}/branding/assets/darkos-start-logo.png" /usr/share/pixmaps/darkos-start-logo.png

# Replace default Debian/XFCE blue backgrounds so custom wallpaper ALWAYS renders on first boot
mkdir -p /usr/share/backgrounds/xfce /usr/share/images/desktop-base
cp -f /usr/share/backgrounds/darkos/wallpaper.png /usr/share/backgrounds/xfce/xfce-verticals.png || true
cp -f /usr/share/backgrounds/darkos/wallpaper.png /usr/share/backgrounds/xfce/xfce-shapes.png || true
cp -f /usr/share/backgrounds/darkos/wallpaper.png /usr/share/backgrounds/xfce/xfce-stripes.png || true
cp -f /usr/share/backgrounds/darkos/wallpaper.png /usr/share/images/desktop-base/default || true

# Generate additional sleek built-in dark wallpapers if ImageMagick is available
if command -v convert >/dev/null 2>&1; then
  convert -size 1280x800 radial-gradient:'#2a1215-#09090c' /usr/share/backgrounds/darkos/obsidian-crimson.png || true
  convert -size 1280x800 radial-gradient:'#2a210f-#09090c' /usr/share/backgrounds/darkos/obsidian-gold.png || true
  convert -size 1280x800 gradient:'#111119-#07070a' /usr/share/backgrounds/darkos/obsidian-night.png || true
  convert "${SRC}/branding/assets/darkos-start-logo.png" -resize 64x64\! /usr/share/pixmaps/darkos-start-logo-sm.png || true
  if [[ -f /usr/share/pixmaps/darkos-start-logo-sm.png ]]; then
    cp -f /usr/share/pixmaps/darkos-start-logo-sm.png /usr/share/pixmaps/darkos-start-logo.png
  fi
fi

echo "[DARKOS Desktop] Installing GTK3 + GTK2 Obsidian Black/Gold/Red theme..."
install -D -m 644 "${SRC}/desktop/themes/DARKOS-Obsidian/gtk-3.0/gtk.css" \
  /usr/share/themes/DARKOS-Obsidian/gtk-3.0/gtk.css
install -D -m 644 "${SRC}/desktop/themes/DARKOS-Obsidian/gtk-2.0/gtkrc" \
  /usr/share/themes/DARKOS-Obsidian/gtk-2.0/gtkrc

echo "[DARKOS Desktop] Installing Plymouth boot/shutdown logo animation theme..."
mkdir -p /usr/share/plymouth/themes/darkos
install -m 644 "${SRC}/boot/plymouth/darkos/darkos.plymouth" /usr/share/plymouth/themes/darkos/darkos.plymouth
install -m 644 "${SRC}/boot/plymouth/darkos/darkos.script" /usr/share/plymouth/themes/darkos/darkos.script
if command -v convert >/dev/null 2>&1; then
  convert "${SRC}/branding/assets/darkos-start-logo.png" -resize 220x220 /usr/share/plymouth/themes/darkos/darkos-logo.png || true
  convert "${SRC}/branding/assets/darkos-wallpaper.png" -resize 1024x768^ -gravity center -extent 1024x768 -modulate 45,95,100 /usr/share/plymouth/themes/darkos/bg.png || true
  convert -size 320x6 xc:'#1b1b24' /usr/share/plymouth/themes/darkos/bar-track.png || true
  convert -size 320x6 gradient:'#c43030-#d4a43a' -rotate 90 -resize 320x6\! /usr/share/plymouth/themes/darkos/bar-fill.png || true
fi

echo "[DARKOS Desktop] Installing GRUB2 theme & permanent auto-boot defaults..."
mkdir -p /boot/grub/themes/darkos
cp -a "${SRC}/boot/grub/themes/darkos/"* /boot/grub/themes/darkos/
if command -v convert >/dev/null 2>&1; then
  convert "${SRC}/branding/assets/darkos-wallpaper.png" -resize 1024x768^ -gravity center -extent 1024x768 -modulate 65,100,100 /boot/grub/themes/darkos/background.png || true
fi
install -D -m 644 "${SRC}/boot/grub/default-grub" /etc/default/grub

echo "[DARKOS Desktop] Configuring LightDM login screen..."
install -D -m 644 "${SRC}/desktop/lightdm/lightdm-gtk-greeter.conf" \
  /etc/lightdm/lightdm-gtk-greeter.conf

echo "[DARKOS Desktop] Configuring built-in Wi-Fi (NetworkManager + b43/iwl3945 preload)..."
install -D -m 644 "${SRC}/drivers/NetworkManager.conf" /etc/NetworkManager/NetworkManager.conf
install -D -m 644 "${SRC}/drivers/darkos-wifi.conf" /etc/modules-load.d/darkos-wifi.conf
mkdir -p /etc/modprobe.d
cat >/etc/modprobe.d/darkos-b43.conf <<EOF
# Enable broad hardware revision support on Broadcom BCM43xx chips (nx7300)
options b43 allhwsupport=1
EOF

echo "[DARKOS Desktop] Installing XFCE4 Windows-style panel, dark xsettings & desktop defaults..."
install -D -m 644 "${SRC}/desktop/xfce4/xfce4-panel.xml" \
  /etc/skel/.config/xfce4/xfconf/xfce-perchannel-xml/xfce4-panel.xml
install -D -m 644 "${SRC}/desktop/xfce4/xfwm4.xml" \
  /etc/skel/.config/xfce4/xfconf/xfce-perchannel-xml/xfwm4.xml
install -D -m 644 "${SRC}/desktop/xfce4/xfce4-desktop.xml" \
  /etc/skel/.config/xfce4/xfconf/xfce-perchannel-xml/xfce4-desktop.xml
install -D -m 644 "${SRC}/desktop/xfce4/xsettings.xml" \
  /etc/skel/.config/xfce4/xfconf/xfce-perchannel-xml/xsettings.xml
install -D -m 644 "${SRC}/desktop/xfce4/xfce4-keyboard-shortcuts.xml" \
  /etc/skel/.config/xfce4/xfconf/xfce-perchannel-xml/xfce4-keyboard-shortcuts.xml
install -D -m 644 "${SRC}/desktop/apps/terminalrc" \
  /etc/skel/.config/xfce4/terminal/terminalrc
install -D -m 644 "${SRC}/desktop/apps/darkos-file-manager.conf" \
  /etc/skel/.config/Thunar/uca.xml

echo "[DARKOS Desktop] Installing passwordless Polkit rules for trusted DARKOS tools..."
install -D -m 644 "${SRC}/base/polkit/49-darkos-nopasswd.rules" \
  /etc/polkit-1/rules.d/49-darkos-nopasswd.rules
install -D -m 644 "${SRC}/base/polkit/49-darkos-nopasswd.pkla" \
  /etc/polkit-1/localauthority/50-local.d/49-darkos-nopasswd.pkla

echo "[DARKOS Desktop] Installing DARKOS applications & system tools..."
mkdir -p /usr/local/bin /usr/local/sbin /etc/xdg/autostart /etc/skel/Desktop
install -D -m 755 "${SRC}/installer/darkos_installer.py" /usr/local/lib/darkos-installer/darkos_installer.py
cp -a "${SRC}/installer/backend" /usr/local/lib/darkos-installer/
ln -sf /usr/local/lib/darkos-installer/darkos_installer.py /usr/local/bin/darkos-installer

install -D -m 755 "${SRC}/desktop/apps/darkos-store.py" /usr/local/bin/darkos-store
install -D -m 755 "${SRC}/desktop/apps/darkos-security-center.py" /usr/local/bin/darkos-security-center
install -D -m 755 "${SRC}/desktop/apps/darkos-terminal.sh" /usr/local/bin/darkos-terminal
install -D -m 755 "${SRC}/desktop/apps/darkos-chromium.sh" /usr/local/bin/darkos-chromium
install -D -m 755 "${SRC}/desktop/apps/darkos-apply-theme.sh" /usr/local/bin/darkos-apply-theme
install -D -m 755 "${SRC}/desktop/apps/darkos-wine-helper.sh" /usr/local/bin/darkos-wine-helper
install -D -m 755 "${SRC}/desktop/apps/darkos-settings.py" /usr/local/bin/darkos-settings
install -D -m 755 "${SRC}/desktop/apps/darkos-monitor.py" /usr/local/bin/darkos-monitor
install -D -m 755 "${SRC}/desktop/apps/darkos-update-center.py" /usr/local/bin/darkos-update-center
install -D -m 755 "${SRC}/desktop/apps/darkos-recorder.py" /usr/local/bin/darkos-recorder
install -D -m 755 "${SRC}/desktop/apps/darkos-wallpaper-manager.py" /usr/local/bin/darkos-wallpaper-manager
install -D -m 755 "${SRC}/desktop/apps/darkos-net-fix.sh" /usr/local/bin/darkos-net-fix
install -D -m 755 "${SRC}/desktop/apps/darkos-browser.py" /usr/local/bin/darkos-browser
install -D -m 755 "${SRC}/desktop/apps/darkos-telegram.sh" /usr/local/bin/darkos-telegram
install -D -m 755 "${SRC}/desktop/apps/darkos-notepad.py" /usr/local/bin/darkos-notepad
install -D -m 755 "${SRC}/drivers/darkos-hwdetect.sh" /usr/local/sbin/darkos-hwdetect.sh
install -D -m 755 "${SRC}/recovery/darkos-recovery.sh" /usr/local/sbin/darkos-recovery
install -D -m 755 "${SRC}/recovery/darkos-backup.sh" /usr/local/bin/darkos-backup

# Hardware driver Xorg config (Intel GMA 950 on HP Compaq nx7300)
install -D -m 644 "${SRC}/drivers/20-intel-gma950.conf" /etc/X11/xorg.conf.d/20-intel-gma950.conf

# Browser crash/hang & RAM tuning (install to ALL Debian Firefox ESR pref locations)
install -D -m 644 "${SRC}/desktop/apps/darkos-browser.conf" /etc/firefox-esr/syspref.js
install -D -m 644 "${SRC}/desktop/apps/darkos-browser.conf" /etc/firefox-esr/firefox-esr.js
install -D -m 644 "${SRC}/desktop/apps/darkos-browser.conf" /usr/lib/firefox-esr/defaults/pref/99-darkos.js

# NOTE: Do NOT export LIBGL_ALWAYS_SOFTWARE=1 globally — it causes blank dark viewports in Chromium on X11.
cat >/etc/profile.d/darkos-browser-env.sh <<EOF
# Safer rendering & sandbox settings for Intel 945GM / GMA 950 (32-bit)
export MOZ_DISABLE_GPU_SANDBOX=1
export WEBKIT_DISABLE_COMPOSITING_MODE=1
export WEBKIT_DISABLE_DMABUF_RENDERER=1
EOF
chmod 0644 /etc/profile.d/darkos-browser-env.sh

# Set crash-proof DARKOS Browser (WebKit2GTK) as default browser and DARKOS NotePad as default editor
mkdir -p /etc/skel/.config
cat >/etc/skel/.config/mimeapps.list <<EOF
[Default Applications]
text/html=darkos-browser.desktop
x-scheme-handler/http=darkos-browser.desktop
x-scheme-handler/https=darkos-browser.desktop
x-scheme-handler/about=darkos-browser.desktop
x-scheme-handler/unknown=darkos-browser.desktop
text/plain=darkos-notepad.desktop
EOF
if command -v update-alternatives >/dev/null 2>&1; then
  update-alternatives --install /usr/bin/x-www-browser x-www-browser /usr/local/bin/darkos-browser 250 || true
  update-alternatives --set x-www-browser /usr/local/bin/darkos-browser || true
fi

# Login autostart enforcing wallpaper, dark theme, round Start logo, GIO trust & Wi-Fi unblock
install -D -m 644 "${SRC}/desktop/apps/darkos-theme.desktop" /etc/xdg/autostart/darkos-theme.desktop

# Desktop entries
install -D -m 644 "${SRC}/installer/darkos-installer.desktop" /usr/share/applications/darkos-installer.desktop
install -D -m 644 "${SRC}/desktop/apps/darkos-browser.desktop" /usr/share/applications/darkos-browser.desktop
install -D -m 644 "${SRC}/desktop/apps/darkos-telegram.desktop" /usr/share/applications/darkos-telegram.desktop
install -D -m 644 "${SRC}/desktop/apps/darkos-notepad.desktop" /usr/share/applications/darkos-notepad.desktop
install -D -m 644 "${SRC}/desktop/apps/darkos-chromium.desktop" /usr/share/applications/darkos-chromium.desktop
install -D -m 644 "${SRC}/desktop/apps/darkos-recorder.desktop" /usr/share/applications/darkos-recorder.desktop
install -D -m 644 "${SRC}/desktop/apps/darkos-wallpaper-manager.desktop" /usr/share/applications/darkos-wallpaper-manager.desktop
install -D -m 644 "${SRC}/desktop/apps/darkos-net-fix.desktop" /usr/share/applications/darkos-net-fix.desktop
install -D -m 644 "${SRC}/desktop/apps/darkos-wine.desktop" /usr/share/applications/darkos-wine.desktop

cat >/usr/share/applications/darkos-store.desktop <<EOF
[Desktop Entry]
Type=Application
Name=DARKOS STORE
Comment=Install and manage verified 32-bit Debian packages
Exec=/usr/local/bin/darkos-store
Icon=system-software-install
Terminal=false
Categories=System;PackageManager;
EOF

cat >/usr/share/applications/darkos-security-center.desktop <<EOF
[Desktop Entry]
Type=Application
Name=DARKOS Security Center
Comment=Authorized 32-bit network diagnostics, auditing and firewall tools
Exec=/usr/local/bin/darkos-security-center
Icon=security-high
Terminal=false
Categories=System;Security;
EOF

cat >/usr/share/applications/darkos-monitor.desktop <<EOF
[Desktop Entry]
Type=Application
Name=DARKOS System Monitor
Comment=Live CPU, RAM, disk, network, battery and thermal monitor
Exec=/usr/local/bin/darkos-monitor
Icon=utilities-system-monitor
Terminal=false
Categories=System;Monitor;
EOF

cat >/usr/share/applications/darkos-settings.desktop <<EOF
[Desktop Entry]
Type=Application
Name=DARKOS Settings
Comment=Display, network, sound, power, user and theme settings
Exec=/usr/local/bin/darkos-settings
Icon=preferences-system
Terminal=false
Categories=Settings;System;
EOF

cat >/usr/share/applications/darkos-update-center.desktop <<EOF
[Desktop Entry]
Type=Application
Name=DARKOS Update Center
Comment=APT system updates, security patches and history
Exec=/usr/local/bin/darkos-update-center
Icon=system-software-update
Terminal=false
Categories=System;Settings;
EOF

# Populate pinned Windows-like taskbar launcher directories (XFCE4 panel plugins 10-14, 16)
pin_launcher() {
  local pid="$1"
  local desktop_file="$2"
  if [[ -f "${desktop_file}" ]]; then
    mkdir -p "/etc/skel/.config/xfce4/panel/launcher-${pid}"
    cp -f "${desktop_file}" "/etc/skel/.config/xfce4/panel/launcher-${pid}/$(basename "${desktop_file}")"
    chmod 755 "/etc/skel/.config/xfce4/panel/launcher-${pid}/$(basename "${desktop_file}")"
  fi
}
pin_launcher 10 /usr/share/applications/darkos-browser.desktop
pin_launcher 11 /usr/share/applications/darkos-telegram.desktop
pin_launcher 12 /usr/share/applications/xfce4-file-manager.desktop
pin_launcher 13 /usr/share/applications/xfce4-terminal-emulator.desktop
pin_launcher 14 /usr/share/applications/darkos-notepad.desktop
pin_launcher 16 /usr/share/applications/darkos-recorder.desktop

# Place key desktop shortcuts directly on user Desktop (marked executable)
for df in \
  /usr/share/applications/darkos-installer.desktop \
  /usr/share/applications/darkos-browser.desktop \
  /usr/share/applications/darkos-telegram.desktop \
  /usr/share/applications/darkos-notepad.desktop \
  /usr/share/applications/darkos-chromium.desktop \
  /usr/share/applications/darkos-recorder.desktop \
  /usr/share/applications/darkos-wallpaper-manager.desktop \
  /usr/share/applications/darkos-net-fix.desktop \
  /usr/share/applications/darkos-store.desktop \
  /usr/share/applications/darkos-security-center.desktop; do
  if [[ -f "${df}" ]]; then
    cp -f "${df}" /etc/skel/Desktop/
    chmod 755 "/etc/skel/Desktop/$(basename "${df}")"
  fi
done

# Copy /etc/skel to live user home if present and mark all Desktop launchers executable
if [[ -d /home/darkos ]]; then
  cp -a /etc/skel/. /home/darkos/
  chmod 755 /home/darkos/Desktop/*.desktop 2>/dev/null || true
  chown -R darkos:darkos /home/darkos
fi
