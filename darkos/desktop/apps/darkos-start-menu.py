#!/usr/bin/env python3
"""DARKOS 11 Start Menu — Lightweight Windows 11-style centered launcher.

Designed specifically for 32-bit x86 (HP Compaq nx7300, Intel GMA 950).
Opens instantaneously with GTK3, zero compositor dependency, live search,
clean Pinned app grid, quick Cyber Tools access, and passwordless power controls.
"""

from __future__ import annotations

import os
import shutil
import subprocess
import sys

import gi
gi.require_version("Gtk", "3.0")
from gi.repository import Gdk, GdkPixbuf, GLib, Gtk

START_CSS = b"""
window#darkos-start {
    background-color: #1f2229;
    color: #f4f6fb;
    border: 1px solid #383e4c;
    border-radius: 14px;
}
entry#start-search {
    background-color: #14161b;
    color: #f4f6fb;
    border: 1px solid #333947;
    border-bottom: 2px solid #60cdff;
    border-radius: 20px;
    padding: 8px 16px;
    font-size: 13px;
}
entry#start-search:focus {
    border-color: #60cdff;
}
button.pin-tile {
    background-color: transparent;
    border: 1px solid transparent;
    border-radius: 10px;
    padding: 10px 6px;
    color: #e8ecf5;
}
button.pin-tile:hover {
    background-color: #2c313d;
    border-color: #404758;
}
button.quick-row {
    background-color: transparent;
    border: 1px solid transparent;
    border-radius: 8px;
    padding: 6px 10px;
    color: #dce2ee;
}
button.quick-row:hover {
    background-color: #2c313d;
}
button.pill-btn {
    background-color: #2a2f3a;
    border: 1px solid #3c4353;
    border-radius: 8px;
    padding: 5px 12px;
    color: #eef2f9;
    font-size: 12px;
}
button.pill-btn:hover {
    background-color: #363d4c;
    border-color: #60cdff;
}
button.power-btn {
    background-color: transparent;
    border: 1px solid transparent;
    border-radius: 8px;
    padding: 6px 9px;
    color: #dce2ee;
}
button.power-btn:hover {
    background-color: #3a2328;
    color: #ff8080;
}
#footer-bar {
    background-color: #17191f;
    border-top: 1px solid #2e3442;
    border-bottom-left-radius: 14px;
    border-bottom-right-radius: 14px;
}
label.section-hdr {
    color: #c9d2e3;
    font-weight: bold;
    font-size: 12px;
}
label.muted {
    color: #8f9bb0;
    font-size: 11px;
}
"""

PINNED_APPS = [
    ("Browser", "web-browser", ["/usr/local/bin/darkos-browser"]),
    ("Telegram", "telegram", ["/usr/local/bin/darkos-telegram"]),
    ("File Explorer", "system-file-manager", ["thunar"]),
    ("Terminal", "utilities-terminal", ["/usr/local/bin/darkos-terminal"]),
    ("NotePad", "accessories-text-editor", ["/usr/local/bin/darkos-notepad"]),
    ("Recorder", "media-record", ["/usr/local/bin/darkos-recorder"]),
    ("Settings", "preferences-system", ["/usr/local/bin/darkos-settings"]),
    ("Wallpaper", "preferences-desktop-wallpaper", ["/usr/local/bin/darkos-wallpaper-manager"]),
    ("Cyber Tools", "security-high", ["/usr/local/bin/darkos-security-center"]),
    ("App Store", "system-software-install", ["/usr/local/bin/darkos-store"]),
    ("Task Manager", "utilities-system-monitor", ["/usr/local/bin/darkos-monitor"]),
    ("Repair Wi-Fi", "network-wireless", ["xfce4-terminal", "--title=DARKOS Wi-Fi Auto-Repair", "-e", "/usr/local/bin/darkos-net-fix"]),
]

QUICK_ITEMS = [
    ("Linux Cybersecurity Terminal", "nmap, tcpdump, tshark, whois, curl, python3", "utilities-terminal", ["/usr/local/bin/darkos-terminal"]),
    ("Downloads Folder", "Open ~/Downloads in File Explorer", "folder-download", ["thunar", os.path.expanduser("~/Downloads")]),
    ("NetSurf Ultra-Light Browser", "Instant 5 MB RAM backup browser", "internet-web-browser", ["netsurf-gtk", "lite.duckduckgo.com/lite/"]),
    ("Firefox ESR (Backup)", "Alternative full browser", "firefox-esr", ["firefox-esr"]),
    ("System Updates", "Keep apps & security tools updated", "system-software-update", ["/usr/local/bin/darkos-update-center"]),
    ("All Applications...", "Browse every installed app", "view-grid-symbolic", ["xfce4-appfinder"]),
]


def _resolve_cmd(cmd: list[str]) -> list[str] | None:
    exe = cmd[0]
    if os.path.isfile(exe) and os.access(exe, os.X_OK):
        return cmd
    found = shutil.which(exe)
    if found:
        return [found, *cmd[1:]]
    return None


class DarkosStartMenu(Gtk.Window):
    def __init__(self, focus_search: bool = False) -> None:
        super().__init__(type=Gtk.WindowType.TOPLEVEL)
        self.set_name("darkos-start")
        self.set_title("DARKOS Start")
        self.set_decorated(False)
        self.set_resizable(False)
        self.set_skip_taskbar_hint(True)
        self.set_skip_pager_hint(True)
        self.set_keep_above(True)
        self.set_type_hint(Gdk.WindowTypeHint.POPUP_MENU)
        self.set_default_size(540, 560)
        self._closing = False

        self._apply_css()
        self._build_ui()
        self._position_centered_bottom()

        self.connect("key-press-event", self._on_key_press)
        self.connect("focus-out-event", self._on_focus_out)
        self.connect("destroy", Gtk.main_quit)

        if focus_search:
            GLib.idle_add(self.search_entry.grab_focus)

    def _apply_css(self) -> None:
        provider = Gtk.CssProvider()
        provider.load_from_data(START_CSS)
        screen = Gdk.Screen.get_default()
        if screen is not None:
            Gtk.StyleContext.add_provider_for_screen(
                screen, provider, Gtk.STYLE_PROVIDER_PRIORITY_APPLICATION
            )

    def _position_centered_bottom(self) -> None:
        display = Gdk.Display.get_default()
        if display is None:
            return
        mon = display.get_primary_monitor() or display.get_monitor(0)
        if mon is None:
            return
        geo = mon.get_geometry()
        w, h = 540, 560
        x = geo.x + max(8, (geo.width - w) // 2)
        y = geo.y + max(8, geo.height - h - 58)
        self.move(x, y)

    def _build_ui(self) -> None:
        outer = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=0)
        self.add(outer)

        body = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=14)
        body.set_border_width(20)
        outer.pack_start(body, True, True, 0)

        # Search Bar
        self.search_entry = Gtk.Entry()
        self.search_entry.set_name("start-search")
        self.search_entry.set_placeholder_text("Search apps, settings, cyber tools, or web...")
        self.search_entry.set_icon_from_icon_name(Gtk.EntryIconPosition.PRIMARY, "edit-find-symbolic")
        self.search_entry.connect("changed", self._on_search_changed)
        self.search_entry.connect("activate", self._on_search_activate)
        body.pack_start(self.search_entry, False, False, 0)

        # Pinned header
        hdr = Gtk.Box(orientation=Gtk.Orientation.HORIZONTAL, spacing=8)
        lbl = Gtk.Label(label="Pinned", xalign=0)
        lbl.get_style_context().add_class("section-hdr")
        hdr.pack_start(lbl, True, True, 0)
        all_btn = Gtk.Button(label="All apps ›")
        all_btn.get_style_context().add_class("pill-btn")
        all_btn.connect("clicked", lambda _b: self._launch(["xfce4-appfinder"]))
        hdr.pack_end(all_btn, False, False, 0)
        body.pack_start(hdr, False, False, 0)

        # Pinned 4-column grid
        self.pin_flow = Gtk.FlowBox()
        self.pin_flow.set_max_children_per_line(4)
        self.pin_flow.set_min_children_per_line(4)
        self.pin_flow.set_selection_mode(Gtk.SelectionMode.NONE)
        self.pin_flow.set_column_spacing(6)
        self.pin_flow.set_row_spacing(6)
        self.pin_flow.set_homogeneous(True)
        body.pack_start(self.pin_flow, False, False, 0)

        # Recommended / Quick section
        rec_lbl = Gtk.Label(label="Recommended & Cyber Tools", xalign=0)
        rec_lbl.get_style_context().add_class("section-hdr")
        body.pack_start(rec_lbl, False, False, 0)

        self.quick_box = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=2)
        body.pack_start(self.quick_box, True, True, 0)

        # Footer user + power bar
        footer = Gtk.Box(orientation=Gtk.Orientation.HORIZONTAL, spacing=10)
        footer.set_name("footer-bar")
        footer.set_border_width(12)
        outer.pack_end(footer, False, False, 0)

        logo_path = "/usr/share/pixmaps/darkos-start-logo.png"
        if os.path.isfile(logo_path):
            try:
                px = GdkPixbuf.Pixbuf.new_from_file_at_scale(logo_path, 22, 22, True)
                footer.pack_start(Gtk.Image.new_from_pixbuf(px), False, False, 0)
            except Exception:
                footer.pack_start(Gtk.Image.new_from_icon_name("avatar-default-symbolic", Gtk.IconSize.BUTTON), False, False, 0)
        else:
            footer.pack_start(Gtk.Image.new_from_icon_name("avatar-default-symbolic", Gtk.IconSize.BUTTON), False, False, 0)

        user_lbl = Gtk.Label(label=os.environ.get("USER", "darkos"))
        user_lbl.set_xalign(0)
        footer.pack_start(user_lbl, True, True, 0)

        for tooltip, icon, action in [
            ("Log Out", "system-log-out-symbolic", ["xfce4-session-logout", "--logout", "--fast"]),
            ("Restart", "system-reboot-symbolic", ["systemctl", "reboot"]),
            ("Shut Down", "system-shutdown-symbolic", ["systemctl", "poweroff"]),
        ]:
            b = Gtk.Button()
            b.set_image(Gtk.Image.new_from_icon_name(icon, Gtk.IconSize.BUTTON))
            b.set_tooltip_text(tooltip)
            b.get_style_context().add_class("power-btn")
            b.connect("clicked", lambda _b, a=action: self._power_action(a))
            footer.pack_end(b, False, False, 0)

        self._populate("")

    def _populate(self, query: str) -> None:
        q = query.strip().lower()

        for c in self.pin_flow.get_children():
            self.pin_flow.remove(c)
        for name, icon, cmd in PINNED_APPS:
            if q and q not in name.lower():
                continue
            btn = Gtk.Button()
            btn.get_style_context().add_class("pin-tile")
            vbox = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=6)
            img = Gtk.Image.new_from_icon_name(icon, Gtk.IconSize.DND)
            img.set_pixel_size(32)
            lbl = Gtk.Label(label=name)
            lbl.set_ellipsize(3)
            vbox.pack_start(img, False, False, 0)
            vbox.pack_start(lbl, False, False, 0)
            btn.add(vbox)
            btn.connect("clicked", lambda _b, c=cmd: self._launch(c))
            self.pin_flow.add(btn)
        self.pin_flow.show_all()

        for c in self.quick_box.get_children():
            self.quick_box.remove(c)
        shown = 0
        for title, sub, icon, cmd in QUICK_ITEMS:
            if q and q not in title.lower() and q not in sub.lower():
                continue
            if not q and shown >= 4:
                break
            row = Gtk.Button()
            row.get_style_context().add_class("quick-row")
            hb = Gtk.Box(orientation=Gtk.Orientation.HORIZONTAL, spacing=10)
            img = Gtk.Image.new_from_icon_name(icon, Gtk.IconSize.LARGE_TOOLBAR)
            tb = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=1)
            t_lbl = Gtk.Label(label=title, xalign=0)
            s_lbl = Gtk.Label(label=sub, xalign=0)
            s_lbl.get_style_context().add_class("muted")
            tb.pack_start(t_lbl, False, False, 0)
            tb.pack_start(s_lbl, False, False, 0)
            hb.pack_start(img, False, False, 0)
            hb.pack_start(tb, True, True, 0)
            row.add(hb)
            row.connect("clicked", lambda _b, c=cmd: self._launch(c))
            self.quick_box.pack_start(row, False, False, 0)
            shown += 1

        if q and shown == 0 and not self.pin_flow.get_children():
            web_btn = Gtk.Button(label=f'Search the web for "{query.strip()}" in Browser')
            web_btn.get_style_context().add_class("pill-btn")
            web_btn.connect("clicked", lambda _b: self._launch(["/usr/local/bin/darkos-browser", query.strip()]))
            self.quick_box.pack_start(web_btn, False, False, 0)

        self.quick_box.show_all()

    def _on_search_changed(self, entry: Gtk.Entry) -> None:
        self._populate(entry.get_text())

    def _on_search_activate(self, entry: Gtk.Entry) -> None:
        q = entry.get_text().strip()
        if not q:
            return
        ql = q.lower()
        for name, _icon, cmd in PINNED_APPS:
            if ql in name.lower():
                self._launch(cmd)
                return
        for title, sub, _icon, cmd in QUICK_ITEMS:
            if ql in title.lower() or ql in sub.lower():
                self._launch(cmd)
                return
        self._launch(["/usr/local/bin/darkos-browser", q])

    def _launch(self, cmd: list[str]) -> None:
        resolved = _resolve_cmd(cmd)
        if resolved is not None:
            subprocess.Popen(resolved, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, start_new_session=True)
        self._close()

    def _power_action(self, cmd: list[str]) -> None:
        if _resolve_cmd(cmd) is not None:
            subprocess.Popen(cmd, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        self._close()

    def _on_key_press(self, _win, event) -> bool:
        if event.keyval == Gdk.KEY_Escape:
            self._close()
            return True
        return False

    def _on_focus_out(self, _win, _event) -> bool:
        self._close()
        return False

    def _close(self) -> None:
        if not self._closing:
            self._closing = True
            self.destroy()


def main() -> None:
    # Single-instance toggle: pressing Start again closes open menu cleanly
    lock_path = f"/tmp/darkos-start-menu-{os.getuid()}.pid"
    if os.path.isfile(lock_path):
        try:
            old_pid = int(open(lock_path, "r", encoding="utf-8").read().strip())
            os.kill(old_pid, 15)
            os.remove(lock_path)
            return
        except Exception:
            try:
                os.remove(lock_path)
            except Exception:
                pass

    with open(lock_path, "w", encoding="utf-8") as f:
        f.write(str(os.getpid()))

    try:
        focus_search = "--search" in sys.argv[1:]
        win = DarkosStartMenu(focus_search=focus_search)
        win.show_all()
        Gtk.main()
    finally:
        try:
            if os.path.isfile(lock_path):
                os.remove(lock_path)
        except Exception:
            pass


if __name__ == "__main__":
    main()
