#!/usr/bin/env bash
# DARKOS X86 Stage 7: Desktop Environment & Application Integration
set -euo pipefail

SRC="/tmp/darkos-build"

echo "[DARKOS Desktop] Installing branding assets..."
install -D -m 644 "${SRC}/branding/assets/darkos-wallpaper.jpg" /usr/share/backgrounds/darkos/wallpaper.jpg
install -D -m 644 "${SRC}/branding/assets/darkos-logo.jpg" /usr/share/pixmaps/darkos-logo.jpg

echo "[DARKOS Desktop] Installing GTK3 Obsidian Black/Gold/Red theme..."
install -D -m 644 "${SRC}/desktop/themes/DARKOS-Obsidian/gtk-3.0/gtk.css" \
  /usr/share/themes/DARKOS-Obsidian/gtk-3.0/gtk.css

echo "[DARKOS Desktop] Configuring LightDM login screen..."
install -D -m 644 "${SRC}/desktop/lightdm/lightdm-gtk-greeter.conf" \
  /etc/lightdm/lightdm-gtk-greeter.conf

echo "[DARKOS Desktop] Installing XFCE4 Windows-style panel, window manager & desktop defaults..."
install -D -m 644 "${SRC}/desktop/xfce4/xfce4-panel.xml" \
  /etc/skel/.config/xfce4/xfconf/xfce-perchannel-xml/xfce4-panel.xml
install -D -m 644 "${SRC}/desktop/xfce4/xfwm4.xml" \
  /etc/skel/.config/xfce4/xfconf/xfce-perchannel-xml/xfwm4.xml
install -D -m 644 "${SRC}/desktop/xfce4/xfce4-desktop.xml" \
  /etc/skel/.config/xfce4/xfconf/xfce-perchannel-xml/xfce4-desktop.xml
install -D -m 644 "${SRC}/desktop/apps/terminalrc" \
  /etc/skel/.config/xfce4/terminal/terminalrc
install -D -m 644 "${SRC}/desktop/apps/darkos-file-manager.conf" \
  /etc/skel/.config/Thunar/uca.xml

echo "[DARKOS Desktop] Installing DARKOS applications & system tools..."
install -D -m 755 "${SRC}/installer/darkos_installer.py" /usr/local/lib/darkos-installer/darkos_installer.py
cp -a "${SRC}/installer/backend" /usr/local/lib/darkos-installer/
ln -sf /usr/local/lib/darkos-installer/darkos_installer.py /usr/local/bin/darkos-installer

install -D -m 755 "${SRC}/desktop/apps/darkos-store.py" /usr/local/bin/darkos-store
install -D -m 755 "${SRC}/desktop/apps/darkos-security-center.py" /usr/local/bin/darkos-security-center
install -D -m 755 "${SRC}/desktop/apps/darkos-terminal.sh" /usr/local/bin/darkos-terminal
install -D -m 755 "${SRC}/desktop/apps/darkos-wine-helper.sh" /usr/local/bin/darkos-wine-helper
install -D -m 755 "${SRC}/desktop/apps/darkos-settings.py" /usr/local/bin/darkos-settings
install -D -m 755 "${SRC}/desktop/apps/darkos-monitor.py" /usr/local/bin/darkos-monitor
install -D -m 755 "${SRC}/desktop/apps/darkos-update-center.py" /usr/local/bin/darkos-update-center
install -D -m 755 "${SRC}/drivers/darkos-hwdetect.sh" /usr/local/sbin/darkos-hwdetect.sh
install -D -m 755 "${SRC}/recovery/darkos-recovery.sh" /usr/local/sbin/darkos-recovery
install -D -m 755 "${SRC}/recovery/darkos-backup.sh" /usr/local/bin/darkos-backup

# Hardware driver Xorg config (Intel GMA 950 on HP Compaq nx7300)
install -D -m 644 "${SRC}/drivers/20-intel-gma950.conf" /etc/X11/xorg.conf.d/20-intel-gma950.conf

# Browser privacy/RAM tuning
install -D -m 644 "${SRC}/desktop/apps/darkos-browser.conf" /etc/firefox-esr/syspref.js

# Desktop entries
install -D -m 644 "${SRC}/installer/darkos-installer.desktop" /usr/share/applications/darkos-installer.desktop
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

# Copy /etc/skel to live user home if present
if [[ -d /home/darkos ]]; then
  cp -a /etc/skel/. /home/darkos/
  chown -R darkos:darkos /home/darkos
fi
