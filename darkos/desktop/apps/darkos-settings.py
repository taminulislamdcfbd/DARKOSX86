#!/usr/bin/env python3
"""DARKOS System Settings (Stage 12) — Launches Real XFCE & Linux Configuration Tools."""

from __future__ import annotations

import shutil
import subprocess

import gi
gi.require_version("Gtk", "3.0")
from gi.repository import Gtk

SECTIONS = [
    ("Wallpaper Manager", "/usr/local/bin/darkos-wallpaper-manager"),
    ("Screen Recorder (DARKOS Studio)", "/usr/local/bin/darkos-recorder"),
    ("Display & Resolution", "xfce4-display-settings"),
    ("Keyboard", "xfce4-keyboard-settings"),
    ("Mouse & Touchpad", "xfce4-mouse-settings"),
    ("Sound / Audio", "pavucontrol"),
    ("Wi-Fi & Ethernet", "nm-connection-editor"),
    ("Bluetooth Manager", "blueman-manager"),
    ("Users & Groups", "users-admin"),
    ("Date & Time", "time-admin"),
    ("Power Management", "xfce4-power-manager-settings"),
    ("Theme & Appearance", "xfce4-appearance-settings"),
    ("Startup Applications", "xfce4-session-settings"),
    ("Installed Apps (DARKOS STORE)", "/usr/local/bin/darkos-store"),
    ("System Updates", "/usr/local/bin/darkos-update-center"),
    ("Firewall (GUFW)", "gufw"),
    ("System Monitor", "/usr/local/bin/darkos-monitor"),
]


class DarkosSettings(Gtk.Window):
    def __init__(self) -> None:
        super().__init__(title="DARKOS System Settings")
        self.set_default_size(620, 480)
        self.set_border_width(14)

        grid = Gtk.Grid(column_spacing=10, row_spacing=10, column_homogeneous=True)
        self.add(grid)

        for idx, (label, cmd) in enumerate(SECTIONS):
            btn = Gtk.Button(label=label)
            btn.connect("clicked", lambda _b, c=cmd: self._launch(c))
            grid.attach(btn, idx % 3, idx // 3, 1, 1)

    def _launch(self, cmd: str) -> None:
        if cmd.startswith("/") or shutil.which(cmd):
            subprocess.Popen([cmd])
        else:
            dlg = Gtk.MessageDialog(
                transient_for=self, flags=0, message_type=Gtk.MessageType.INFO,
                buttons=Gtk.ButtonsType.OK,
                text=f"'{cmd}' is not installed on this system. Install it via DARKOS STORE.",
            )
            dlg.run()
            dlg.destroy()


def main() -> None:
    win = DarkosSettings()
    win.connect("destroy", Gtk.main_quit)
    win.show_all()
    Gtk.main()


if __name__ == "__main__":
    main()
