#!/usr/bin/env python3
"""DARKOS X86 Stage 6: Graphical GTK3 System Installer (Bilingual: Bengali & English)."""

from __future__ import annotations

import os
import sys
import threading
import subprocess

import gi
gi.require_version("Gtk", "3.0")
from gi.repository import Gtk, GLib

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
if BASE_DIR not in sys.path:
    sys.path.insert(0, BASE_DIR)

from backend.disk_ops import detect_disks, install_darkos, validate_hostname, validate_username
from backend.i18n import tr

TIMEZONES = ["Asia/Dhaka", "Asia/Kolkata", "UTC", "Europe/London", "America/New_York"]
KEYBOARDS = [("US English", "us"), ("Bengali (Probhat/Inscript)", "bd"), ("UK English", "gb")]


class DarkosInstaller(Gtk.Window):
    def __init__(self) -> None:
        super().__init__(title="DARKOS X86 Installer")
        self.set_default_size(760, 560)
        self.set_position(Gtk.WindowPosition.CENTER)
        self.set_border_width(18)

        self.lang = "en"
        self.disks = []
        self.selected_disk_path = ""
        self.selected_root_part = ""

        self._apply_css()

        outer = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=14)
        self.add(outer)

        # Header
        hdr = Gtk.Box(orientation=Gtk.Orientation.HORIZONTAL, spacing=12)
        self.title_lbl = Gtk.Label()
        self.title_lbl.set_xalign(0)
        self.title_lbl.get_style_context().add_class("darkos-title")
        hdr.pack_start(self.title_lbl, True, True, 0)

        self.lang_switch = Gtk.ComboBoxText()
        self.lang_switch.append("en", "English")
        self.lang_switch.append("bn", "বাংলা")
        self.lang_switch.set_active_id("en")
        self.lang_switch.connect("changed", self._on_lang_changed)
        hdr.pack_end(self.lang_switch, False, False, 0)
        outer.pack_start(hdr, False, False, 0)

        self.stack = Gtk.Stack()
        self.stack.set_transition_type(Gtk.StackTransitionType.SLIDE_LEFT_RIGHT)
        outer.pack_start(self.stack, True, True, 0)

        self._build_welcome_page()
        self._build_disk_page()
        self._build_user_page()
        self._build_summary_page()
        self._build_progress_page()
        self._build_complete_page()

        # Footer navigation
        nav = Gtk.Box(orientation=Gtk.Orientation.HORIZONTAL, spacing=10)
        self.back_btn = Gtk.Button(label="Back")
        self.back_btn.connect("clicked", self._go_back)
        self.next_btn = Gtk.Button(label="Continue")
        self.next_btn.get_style_context().add_class("darkos-primary")
        self.next_btn.connect("clicked", self._go_next)
        nav.pack_start(self.back_btn, False, False, 0)
        nav.pack_end(self.next_btn, False, False, 0)
        outer.pack_start(nav, False, False, 0)

        self.pages = ["welcome", "disk", "user", "summary", "progress", "complete"]
        self.page_idx = 0
        self._refresh_texts()
        self._update_nav()

    def _apply_css(self) -> None:
        css = b"""
        window { background-color: #0b0b0e; color: #f2f0eb; }
        label { color: #f2f0eb; }
        .darkos-title { color: #d4a43a; font-size: 20px; font-weight: bold; }
        .darkos-section { color: #d4a43a; font-size: 16px; font-weight: bold; }
        .darkos-muted { color: #a8a29e; font-size: 12px; }
        button.darkos-primary { background: #c43030; color: #ffffff; border: 1px solid #d4a43a; font-weight: bold; }
        button.darkos-primary:hover { background: #a82424; }
        entry, combobox button { background: #141419; color: #f2f0eb; border: 1px solid #2e2e36; }
        progressbar trough { background: #1a1a20; }
        progressbar progress { background: #d4a43a; }
        """
        provider = Gtk.CssProvider()
        provider.load_from_data(css)
        Gtk.StyleContext.add_provider_for_screen(
            self.get_screen(), provider, Gtk.STYLE_PROVIDER_PRIORITY_APPLICATION
        )

    def _build_welcome_page(self) -> None:
        box = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=12)
        self.welcome_heading = Gtk.Label(xalign=0)
        self.welcome_heading.get_style_context().add_class("darkos-section")
        self.welcome_body = Gtk.Label(xalign=0)
        self.welcome_body.set_line_wrap(True)
        box.pack_start(self.welcome_heading, False, False, 0)
        box.pack_start(self.welcome_body, False, False, 0)

        grid = Gtk.Grid(column_spacing=12, row_spacing=10)
        self.kb_lbl = Gtk.Label(xalign=0)
        self.kb_combo = Gtk.ComboBoxText()
        for label, code in KEYBOARDS:
            self.kb_combo.append(code, label)
        self.kb_combo.set_active(0)

        self.tz_lbl = Gtk.Label(xalign=0)
        self.tz_combo = Gtk.ComboBoxText()
        for tz in TIMEZONES:
            self.tz_combo.append(tz, tz)
        self.tz_combo.set_active_id("Asia/Dhaka")

        grid.attach(self.kb_lbl, 0, 0, 1, 1)
        grid.attach(self.kb_combo, 1, 0, 1, 1)
        grid.attach(self.tz_lbl, 0, 1, 1, 1)
        grid.attach(self.tz_combo, 1, 1, 1, 1)
        box.pack_start(grid, False, False, 10)
        self.stack.add_named(box, "welcome")

    def _build_disk_page(self) -> None:
        box = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=10)
        self.disk_heading = Gtk.Label(xalign=0)
        self.disk_heading.get_style_context().add_class("darkos-section")
        box.pack_start(self.disk_heading, False, False, 0)

        self.mode_auto = Gtk.RadioButton.new_with_label_from_widget(None, "Automatic")
        self.mode_manual = Gtk.RadioButton.new_with_label_from_widget(self.mode_auto, "Manual")
        self.mode_auto.set_active(True)
        box.pack_start(self.mode_auto, False, False, 0)
        box.pack_start(self.mode_manual, False, False, 0)

        self.disk_combo = Gtk.ComboBoxText()
        self.part_entry = Gtk.Entry()
        self.part_entry.set_placeholder_text("/dev/sda1 (manual mode root partition)")
        box.pack_start(self.disk_combo, False, False, 0)
        box.pack_start(self.part_entry, False, False, 0)

        row = Gtk.Box(orientation=Gtk.Orientation.HORIZONTAL, spacing=12)
        self.fs_lbl = Gtk.Label(xalign=0)
        self.fs_combo = Gtk.ComboBoxText()
        self.fs_combo.append("ext4", "ext4 (Recommended)")
        self.fs_combo.append("btrfs", "btrfs")
        self.fs_combo.set_active_id("ext4")
        row.pack_start(self.fs_lbl, False, False, 0)
        row.pack_start(self.fs_combo, False, False, 0)
        box.pack_start(row, False, False, 0)

        self.swap_chk = Gtk.CheckButton()
        self.swap_chk.set_active(True)
        box.pack_start(self.swap_chk, False, False, 0)

        refresh_btn = Gtk.Button(label="Refresh Disks (lsblk)")
        refresh_btn.connect("clicked", lambda *_: self._load_disks())
        box.pack_start(refresh_btn, False, False, 0)

        self.stack.add_named(box, "disk")
        self._load_disks()

    def _load_disks(self) -> None:
        self.disk_combo.remove_all()
        try:
            self.disks = detect_disks()
            for d in self.disks:
                tag = "USB/Removable" if d.removable else "Internal"
                self.disk_combo.append(d.path, f"{d.path} — {d.size} — {d.model} ({tag})")
            if self.disks:
                self.disk_combo.set_active(0)
        except Exception as exc:
            self.disk_combo.append("", f"Disk detection error: {exc}")
            self.disk_combo.set_active(0)

    def _build_user_page(self) -> None:
        box = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=10)
        self.user_heading = Gtk.Label(xalign=0)
        self.user_heading.get_style_context().add_class("darkos-section")
        box.pack_start(self.user_heading, False, False, 0)

        grid = Gtk.Grid(column_spacing=12, row_spacing=10)
        self.hostname_lbl = Gtk.Label(xalign=0)
        self.hostname_entry = Gtk.Entry(text="darkos-nx7300")
        self.fullname_lbl = Gtk.Label(xalign=0)
        self.fullname_entry = Gtk.Entry()
        self.username_lbl = Gtk.Label(xalign=0)
        self.username_entry = Gtk.Entry(text="user")
        self.pw_lbl = Gtk.Label(xalign=0)
        self.pw_entry = Gtk.Entry(visibility=False)
        self.pw2_lbl = Gtk.Label(xalign=0)
        self.pw2_entry = Gtk.Entry(visibility=False)

        for row_idx, (lbl, widget) in enumerate([
            (self.hostname_lbl, self.hostname_entry),
            (self.fullname_lbl, self.fullname_entry),
            (self.username_lbl, self.username_entry),
            (self.pw_lbl, self.pw_entry),
            (self.pw2_lbl, self.pw2_entry),
        ]):
            grid.attach(lbl, 0, row_idx, 1, 1)
            grid.attach(widget, 1, row_idx, 1, 1)
        box.pack_start(grid, False, False, 4)
        self.stack.add_named(box, "user")

    def _build_summary_page(self) -> None:
        box = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=12)
        self.summary_heading = Gtk.Label(xalign=0)
        self.summary_heading.get_style_context().add_class("darkos-section")
        self.summary_lbl = Gtk.Label(xalign=0)
        self.summary_lbl.set_line_wrap(True)
        self.consent_chk = Gtk.CheckButton()
        box.pack_start(self.summary_heading, False, False, 0)
        box.pack_start(self.summary_lbl, False, False, 0)
        box.pack_start(self.consent_chk, False, False, 10)
        self.stack.add_named(box, "summary")

    def _build_progress_page(self) -> None:
        box = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=12)
        self.progress_bar = Gtk.ProgressBar()
        self.progress_bar.set_show_text(True)
        self.progress_status = Gtk.Label(xalign=0, label="Preparing...")
        self.progress_status.set_line_wrap(True)
        box.pack_start(self.progress_bar, False, False, 20)
        box.pack_start(self.progress_status, False, False, 0)
        self.stack.add_named(box, "progress")

    def _build_complete_page(self) -> None:
        box = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=14)
        self.complete_heading = Gtk.Label(xalign=0)
        self.complete_heading.get_style_context().add_class("darkos-section")
        self.complete_body = Gtk.Label(xalign=0)
        self.complete_body.set_line_wrap(True)
        self.reboot_btn = Gtk.Button(label="Reboot Now")
        self.reboot_btn.get_style_context().add_class("darkos-primary")
        self.reboot_btn.connect("clicked", lambda *_: subprocess.Popen(["systemctl", "reboot"]))
        box.pack_start(self.complete_heading, False, False, 0)
        box.pack_start(self.complete_body, False, False, 0)
        box.pack_start(self.reboot_btn, False, False, 12)
        self.stack.add_named(box, "complete")

    def _on_lang_changed(self, combo: Gtk.ComboBoxText) -> None:
        self.lang = combo.get_active_id() or "en"
        self._refresh_texts()

    def _refresh_texts(self) -> None:
        l = self.lang
        self.set_title(tr(l, "title"))
        self.title_lbl.set_text(tr(l, "title"))
        self.welcome_heading.set_text(tr(l, "welcome_heading"))
        self.welcome_body.set_text(tr(l, "welcome_body"))
        self.kb_lbl.set_text(tr(l, "kb_label"))
        self.tz_lbl.set_text(tr(l, "tz_label"))
        self.disk_heading.set_text(tr(l, "disk_heading"))
        self.mode_auto.set_label(tr(l, "disk_mode_auto"))
        self.mode_manual.set_label(tr(l, "disk_mode_manual"))
        self.fs_lbl.set_text(tr(l, "fs_label"))
        self.swap_chk.set_label(tr(l, "swap_label"))
        self.user_heading.set_text(tr(l, "user_heading"))
        self.hostname_lbl.set_text(tr(l, "hostname_label"))
        self.fullname_lbl.set_text(tr(l, "fullname_label"))
        self.username_lbl.set_text(tr(l, "username_label"))
        self.pw_lbl.set_text(tr(l, "password_label"))
        self.pw2_lbl.set_text(tr(l, "confirm_pw_label"))
        self.summary_heading.set_text(tr(l, "summary_heading"))
        self.consent_chk.set_label(tr(l, "consent_text"))
        self.complete_heading.set_text(tr(l, "complete_heading"))
        self.complete_body.set_text(tr(l, "complete_body"))
        self.reboot_btn.set_label(tr(l, "reboot_btn"))
        self._update_nav()

    def _update_nav(self) -> None:
        page = self.pages[self.page_idx]
        self.back_btn.set_visible(page in ("disk", "user", "summary"))
        self.next_btn.set_visible(page in ("welcome", "disk", "user", "summary", "complete"))
        self.back_btn.set_label(tr(self.lang, "back_btn"))
        if page == "summary":
            self.next_btn.set_label(tr(self.lang, "install_btn"))
        elif page == "complete":
            self.next_btn.set_label(tr(self.lang, "close_btn"))
        else:
            self.next_btn.set_label(tr(self.lang, "next_btn"))

    def _show_error(self, msg: str) -> None:
        dlg = Gtk.MessageDialog(
            transient_for=self, flags=0, message_type=Gtk.MessageType.ERROR,
            buttons=Gtk.ButtonsType.OK, text=msg,
        )
        dlg.run()
        dlg.destroy()

    def _go_back(self, *_) -> None:
        if self.page_idx > 0:
            self.page_idx -= 1
            self.stack.set_visible_child_name(self.pages[self.page_idx])
            self._update_nav()

    def _go_next(self, *_) -> None:
        page = self.pages[self.page_idx]
        if page == "complete":
            Gtk.main_quit()
            return
        if page == "disk":
            disk = self.disk_combo.get_active_id() or ""
            if not disk:
                self._show_error(tr(self.lang, "err_no_disk"))
                return
        if page == "user":
            u = self.username_entry.get_text().strip()
            h = self.hostname_entry.get_text().strip()
            if not validate_username(u) or not validate_hostname(h):
                self._show_error(tr(self.lang, "err_pw_mismatch"))
                return
            if self.pw_entry.get_text() != self.pw2_entry.get_text() or len(self.pw_entry.get_text()) < 4:
                self._show_error(tr(self.lang, "err_pw_mismatch"))
                return
            mode = "auto" if self.mode_auto.get_active() else "manual"
            target = self.disk_combo.get_active_id() or ""
            part = self.part_entry.get_text().strip()
            self.summary_lbl.set_text(
                f"Target Disk: {target}\n"
                f"Mode: {mode.upper()} {'(' + part + ')' if mode == 'manual' else '(MBR Legacy BIOS)'}\n"
                f"Filesystem: {self.fs_combo.get_active_id()}\n"
                f"Swap File: {'Yes (2 GB)' if self.swap_chk.get_active() else 'No'}\n"
                f"Hostname: {h}\nUser: {u}\n"
                f"Locale: {'bn_BD.UTF-8' if self.lang == 'bn' else 'en_US.UTF-8'}\n"
                f"Timezone: {self.tz_combo.get_active_id()}"
            )
        if page == "summary":
            if not self.consent_chk.get_active():
                self._show_error(tr(self.lang, "err_no_consent"))
                return
            self.page_idx += 1
            self.stack.set_visible_child_name("progress")
            self._update_nav()
            self._start_install()
            return
        self.page_idx += 1
        self.stack.set_visible_child_name(self.pages[self.page_idx])
        self._update_nav()

    def _start_install(self) -> None:
        kwargs = dict(
            mode="auto" if self.mode_auto.get_active() else "manual",
            target_disk=self.disk_combo.get_active_id() or "",
            root_partition=self.part_entry.get_text().strip() or None,
            filesystem=self.fs_combo.get_active_id() or "ext4",
            create_swapfile=self.swap_chk.get_active(),
            hostname=self.hostname_entry.get_text().strip(),
            fullname=self.fullname_entry.get_text().strip(),
            username=self.username_entry.get_text().strip(),
            password=self.pw_entry.get_text(),
            locale="bn_BD.UTF-8" if self.lang == "bn" else "en_US.UTF-8",
            timezone=self.tz_combo.get_active_id() or "Asia/Dhaka",
            keyboard=self.kb_combo.get_active_id() or "us",
            user_confirmed=True,
        )

        def on_progress(frac: float, message: str) -> None:
            GLib.idle_add(self.progress_bar.set_fraction, frac)
            GLib.idle_add(self.progress_bar.set_text, f"{int(frac * 100)}%")
            GLib.idle_add(self.progress_status.set_text, message)

        def worker() -> None:
            try:
                install_darkos(progress_cb=on_progress, **kwargs)
                GLib.idle_add(self._finish_ok)
            except Exception as exc:
                GLib.idle_add(self._finish_err, str(exc))

        threading.Thread(target=worker, daemon=True).start()

    def _finish_ok(self) -> None:
        self.page_idx = self.pages.index("complete")
        self.stack.set_visible_child_name("complete")
        self._update_nav()

    def _finish_err(self, message: str) -> None:
        self._show_error(f"Installation failed: {message}")
        self.page_idx = self.pages.index("summary")
        self.stack.set_visible_child_name("summary")
        self._update_nav()


def main() -> None:
    win = DarkosInstaller()
    win.connect("destroy", Gtk.main_quit)
    win.show_all()
    Gtk.main()


if __name__ == "__main__":
    main()
