#!/usr/bin/env python3
"""DARKOS SECURITY CENTER (Stage 10) — Authorized 32-bit Security Workspace.

Integrates real, legitimate Debian 12 (i386) security diagnostics, auditing,
integrity, firewall, privacy, and authorized assessment tools.
No malware, credential theft, or unauthorized access tools are included.
"""

from __future__ import annotations

import shutil
import subprocess
import threading

import gi
gi.require_version("Gtk", "3.0")
from gi.repository import Gtk, GLib

TOOLS = [
    ("1. Network Diagnostics", "Interface & Routing Status", ["ip", "-br", "addr"], False),
    ("1. Network Diagnostics", "Default Routes & Gateways", ["ip", "route"], False),
    ("2. Network Monitoring", "Active Listening Sockets", ["ss", "-tulnp"], True),
    ("3. DNS Tools", "Check DNS Resolution (debian.org)", ["dig", "+short", "deb.debian.org"], False),
    ("4. IP Information", "ARP / Neighbor Table", ["ip", "neigh"], False),
    ("5. System Auditing", "Lynis Quick System Audit", ["lynis", "audit", "system", "--quick"], True),
    ("6. File Integrity", "Check /etc/passwd & shadow perms", ["ls", "-l", "/etc/passwd", "/etc/shadow", "/etc/sudoers"], False),
    ("7. Log Analysis", "Recent Auth & Boot Errors (journalctl)", ["journalctl", "-p", "err", "-n", "40", "--no-pager"], True),
    ("8. Password Strength Audit", "Audit Sample Policy (cracklib-check)", ["sh", "-c", "printf '%s' 'ChangeMe123!' | cracklib-check"], False),
    ("9. Firewall Management", "UFW Firewall Status", ["ufw", "status", "verbose"], True),
    ("10. Wi-Fi Diagnostics", "Wireless Interfaces & RFKill", ["sh", "-c", "iw dev; echo '---'; rfkill list"], False),
    ("11. Privacy Tools", "Check Tor Service Status", ["systemctl", "status", "tor", "--no-pager"], False),
    ("12. Vulnerability Assessment", "Localhost Open Port Self-Audit (nmap)", ["nmap", "-sT", "-T3", "127.0.0.1"], False),
]


class DarkosSecurityCenter(Gtk.Window):
    def __init__(self) -> None:
        super().__init__(title="DARKOS Security Center — Authorized 32-bit Workspace")
        self.set_default_size(940, 600)
        self.set_border_width(12)

        main = Gtk.Box(orientation=Gtk.Orientation.HORIZONTAL, spacing=12)
        self.add(main)

        left = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=6)
        left.set_size_request(330, -1)
        left.pack_start(Gtk.Label(label="12 Authorized Security Categories", xalign=0), False, False, 0)

        self.store = Gtk.ListStore(str, str, int)
        for idx, (cat, label, _, _) in enumerate(TOOLS):
            self.store.append([cat, label, idx])

        self.tree = Gtk.TreeView(model=self.store)
        for i, title in enumerate(("Category", "Action")):
            col = Gtk.TreeViewColumn(title, Gtk.CellRendererText(), text=i)
            col.set_resizable(True)
            self.tree.append_column(col)

        scroll_l = Gtk.ScrolledWindow()
        scroll_l.add(self.tree)
        left.pack_start(scroll_l, True, True, 0)

        run_btn = Gtk.Button(label="Run Selected Check")
        run_btn.connect("clicked", self._run_selected)
        term_btn = Gtk.Button(label="Open DARKOS Terminal")
        term_btn.connect("clicked", lambda *_: subprocess.Popen(["/usr/local/bin/darkos-terminal"]))
        left.pack_start(run_btn, False, False, 0)
        left.pack_start(term_btn, False, False, 0)
        main.pack_start(left, False, False, 0)

        right = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=6)
        self.info_lbl = Gtk.Label(
            label="Notice: Run security tests strictly on systems and networks you own or are authorized to audit.",
            xalign=0,
        )
        self.info_lbl.set_line_wrap(True)
        right.pack_start(self.info_lbl, False, False, 0)

        self.out_buf = Gtk.TextBuffer()
        view = Gtk.TextView(buffer=self.out_buf, editable=False, monospace=True)
        scroll_r = Gtk.ScrolledWindow()
        scroll_r.add(view)
        right.pack_start(scroll_r, True, True, 0)
        main.pack_start(right, True, True, 0)

    def _append(self, text: str) -> None:
        end = self.out_buf.get_end_iter()
        self.out_buf.insert(end, text)

    def _run_selected(self, *_) -> None:
        sel = self.tree.get_selection()
        model, it = sel.get_selected()
        if not it:
            return
        idx = model[it][2]
        cat, label, cmd, needs_root = TOOLS[idx]

        binary = cmd[0]
        if binary != "sh" and not shutil.which(binary):
            self._append(f"\n[{cat}] Tool '{binary}' is not installed. Install via DARKOS STORE.\n")
            return

        full_cmd = ["pkexec", *cmd] if needs_root else cmd

        def worker() -> None:
            GLib.idle_add(self._append, f"\n=== {cat}: {label} ===\n$ {' '.join(full_cmd)}\n")
            try:
                proc = subprocess.Popen(
                    full_cmd, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True
                )
                assert proc.stdout is not None
                for line in proc.stdout:
                    GLib.idle_add(self._append, line)
                proc.wait()
                GLib.idle_add(self._append, f"[Completed with exit code {proc.returncode}]\n")
            except Exception as exc:
                GLib.idle_add(self._append, f"[Error: {exc}]\n")

        threading.Thread(target=worker, daemon=True).start()


def main() -> None:
    win = DarkosSecurityCenter()
    win.connect("destroy", Gtk.main_quit)
    win.show_all()
    Gtk.main()


if __name__ == "__main__":
    main()
