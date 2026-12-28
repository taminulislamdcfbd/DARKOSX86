#!/usr/bin/env python3
"""DARKOS Update Center — Real APT Updates, Security Upgrades & History Viewer."""

from __future__ import annotations

import os
import subprocess
import threading

import gi
gi.require_version("Gtk", "3.0")
from gi.repository import Gtk, GLib


class DarkosUpdateCenter(Gtk.Window):
    def __init__(self) -> None:
        super().__init__(title="DARKOS Update Center")
        self.set_default_size(760, 500)
        self.set_border_width(12)

        box = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=10)
        self.add(box)

        bar = Gtk.Box(orientation=Gtk.Orientation.HORIZONTAL, spacing=8)
        for label, cmd in [
            ("Check Updates (apt update)", ["pkexec", "apt-get", "update"]),
            ("Install Security & System Upgrades", ["pkexec", "apt-get", "upgrade", "-y"]),
            ("Repair Dependencies", ["pkexec", "apt-get", "-f", "install", "-y"]),
            ("View APT History", ["cat", "/var/log/apt/history.log"]),
        ]:
            btn = Gtk.Button(label=label)
            btn.connect("clicked", lambda _b, c=cmd: self._run(c))
            bar.pack_start(btn, False, False, 0)
        box.pack_start(bar, False, False, 0)

        self.buf = Gtk.TextBuffer()
        tv = Gtk.TextView(buffer=self.buf, editable=False, monospace=True)
        sc = Gtk.ScrolledWindow()
        sc.add(tv)
        box.pack_start(sc, True, True, 0)

        if os.path.exists("/var/log/apt/history.log"):
            self._append("Ready. Click 'Check Updates' to refresh Debian 12 Bookworm (i386) package lists.\n")

    def _append(self, text: str) -> None:
        end = self.buf.get_end_iter()
        self.buf.insert(end, text)

    def _run(self, cmd: list[str]) -> None:
        def worker() -> None:
            GLib.idle_add(self._append, f"\n$ {' '.join(cmd)}\n")
            proc = subprocess.Popen(cmd, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True)
            assert proc.stdout is not None
            for line in proc.stdout:
                GLib.idle_add(self._append, line)
            proc.wait()
            GLib.idle_add(self._append, f"[Exit code {proc.returncode}]\n")

        threading.Thread(target=worker, daemon=True).start()


def main() -> None:
    win = DarkosUpdateCenter()
    win.connect("destroy", Gtk.main_quit)
    win.show_all()
    Gtk.main()


if __name__ == "__main__":
    main()
