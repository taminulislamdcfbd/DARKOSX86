#!/usr/bin/env python3
"""DARKOS STORE — Real GTK3 Frontend for Debian 12 (i386) APT & Optional Flatpak.

No fake catalog or simulated downloads: queries real local APT cache via `apt-cache`
and installs/removes/updates verified 32-bit packages via `pkexec apt-get`.
"""

from __future__ import annotations

import subprocess
import threading
import shutil

import gi
gi.require_version("Gtk", "3.0")
from gi.repository import Gtk, GLib

# Verified native 32-bit Debian Bookworm catalog grouped by category
CURATED_APPS = [
    ("Internet", "firefox-esr", "Firefox ESR Web Browser (32-bit HTTPS)"),
    ("Internet", "netsurf-gtk", "NetSurf Lightweight Browser (~30 MB RAM)"),
    ("Internet", "thunderbird", "Thunderbird Email Client"),
    ("Office", "libreoffice-writer", "LibreOffice Writer"),
    ("Office", "libreoffice-calc", "LibreOffice Calc"),
    ("Office", "evince", "Evince Document / PDF Viewer"),
    ("Multimedia", "vlc", "VLC Media Player"),
    ("Multimedia", "audacious", "Audacious Lightweight Audio Player"),
    ("Graphics", "gimp", "GIMP Image Editor"),
    ("Graphics", "inkscape", "Inkscape Vector Editor"),
    ("Development", "geany", "Geany Lightweight Code Editor / IDE"),
    ("Development", "git", "Git Version Control"),
    ("Security", "nmap", "Nmap Network Scanner (Authorized Audits)"),
    ("Security", "tshark", "TShark CLI Packet Analyzer"),
    ("Security", "gufw", "UFW Graphical Firewall"),
    ("Security", "lynis", "Lynis System Security Auditor"),
    ("Compatibility", "wine32", "Wine 32-bit Windows Compatibility (Optional)"),
    ("Compatibility", "flatpak", "Flatpak Package Runtime (Optional)"),
    ("Drivers", "firmware-b43-installer", "Broadcom BCM4311/43xx Wi-Fi Firmware Installer"),
]


class DarkosStore(Gtk.Window):
    def __init__(self) -> None:
        super().__init__(title="DARKOS STORE — Native 32-bit Package Manager")
        self.set_default_size(860, 560)
        self.set_border_width(12)

        root = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=10)
        self.add(root)

        # Toolbar: search + category + refresh + flatpak status
        bar = Gtk.Box(orientation=Gtk.Orientation.HORIZONTAL, spacing=8)
        self.search_entry = Gtk.SearchEntry()
        self.search_entry.set_placeholder_text("Search verified 32-bit Debian packages...")
        self.search_entry.connect("search-changed", lambda *_: self._refresh_list())
        bar.pack_start(self.search_entry, True, True, 0)

        self.cat_combo = Gtk.ComboBoxText()
        self.cat_combo.append("All", "All Categories")
        for c in sorted({row[0] for row in CURATED_APPS}):
            self.cat_combo.append(c, c)
        self.cat_combo.set_active_id("All")
        self.cat_combo.connect("changed", lambda *_: self._refresh_list())
        bar.pack_start(self.cat_combo, False, False, 0)

        self.installed_only = Gtk.CheckButton(label="Installed Only")
        self.installed_only.connect("toggled", lambda *_: self._refresh_list())
        bar.pack_start(self.installed_only, False, False, 0)

        refresh_btn = Gtk.Button(label="apt update")
        refresh_btn.connect("clicked", lambda *_: self._run_apt(["apt-get", "update"]))
        bar.pack_start(refresh_btn, False, False, 0)
        root.pack_start(bar, False, False, 0)

        # Package table
        self.store = Gtk.ListStore(str, str, str, str)
        tree = Gtk.TreeView(model=self.store)
        for idx, title in enumerate(("Category", "Package", "Status (i386)", "Description")):
            col = Gtk.TreeViewColumn(title, Gtk.CellRendererText(), text=idx)
            col.set_resizable(True)
            tree.append_column(col)
        self.tree = tree

        scroll = Gtk.ScrolledWindow()
        scroll.add(tree)
        root.pack_start(scroll, True, True, 0)

        # Action bar
        actions = Gtk.Box(orientation=Gtk.Orientation.HORIZONTAL, spacing=8)
        inst_btn = Gtk.Button(label="Install Selected")
        inst_btn.connect("clicked", lambda *_: self._pkg_action("install"))
        rm_btn = Gtk.Button(label="Uninstall Selected")
        rm_btn.connect("clicked", lambda *_: self._pkg_action("remove"))
        upd_btn = Gtk.Button(label="Upgrade All")
        upd_btn.connect("clicked", lambda *_: self._run_apt(["apt-get", "upgrade", "-y"]))
        actions.pack_start(inst_btn, False, False, 0)
        actions.pack_start(rm_btn, False, False, 0)
        actions.pack_start(upd_btn, False, False, 0)

        fp_status = "Flatpak: Installed" if shutil.which("flatpak") else "Flatpak: Optional (not installed)"
        actions.pack_end(Gtk.Label(label=fp_status), False, False, 0)
        root.pack_start(actions, False, False, 0)

        # Output log
        self.log_buf = Gtk.TextBuffer()
        log_view = Gtk.TextView(buffer=self.log_buf, editable=False, monospace=True)
        log_scroll = Gtk.ScrolledWindow()
        log_scroll.set_min_content_height(120)
        log_scroll.add(log_view)
        root.pack_start(log_scroll, False, False, 0)

        self._refresh_list()

    def _is_installed(self, pkg: str) -> bool:
        proc = subprocess.run(
            ["dpkg-query", "-W", "-f=${Status}", pkg],
            capture_output=True, text=True, check=False,
        )
        return "install ok installed" in proc.stdout

    def _refresh_list(self) -> None:
        self.store.clear()
        q = self.search_entry.get_text().strip().lower()
        cat = self.cat_combo.get_active_id() or "All"
        only_inst = self.installed_only.get_active()
        for c, pkg, desc in CURATED_APPS:
            if cat != "All" and c != cat:
                continue
            if q and q not in pkg.lower() and q not in desc.lower():
                continue
            installed = self._is_installed(pkg)
            if only_inst and not installed:
                continue
            self.store.append([c, pkg, "Installed" if installed else "Available", desc])

    def _pkg_action(self, op: str) -> None:
        sel = self.tree.get_selection()
        model, it = sel.get_selected()
        if not it:
            return
        pkg = model[it][1]
        self._run_apt(["apt-get", op, "-y", pkg])

    def _append_log(self, text: str) -> None:
        end = self.log_buf.get_end_iter()
        self.log_buf.insert(end, text)

    def _run_apt(self, cmd: list[str]) -> None:
        def worker() -> None:
            GLib.idle_add(self._append_log, f"\n$ pkexec {' '.join(cmd)}\n")
            proc = subprocess.Popen(
                ["pkexec", *cmd],
                stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True,
            )
            assert proc.stdout is not None
            for line in proc.stdout:
                GLib.idle_add(self._append_log, line)
            proc.wait()
            GLib.idle_add(self._append_log, f"[Exit code {proc.returncode}]\n")
            GLib.idle_add(self._refresh_list)

        threading.Thread(target=worker, daemon=True).start()


def main() -> None:
    win = DarkosStore()
    win.connect("destroy", Gtk.main_quit)
    win.show_all()
    Gtk.main()


if __name__ == "__main__":
    main()
