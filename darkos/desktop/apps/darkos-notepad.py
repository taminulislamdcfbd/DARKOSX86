#!/usr/bin/env python3
"""DARKOS NotePad — Sleek Dark Linux Code & Text Editor (Obsidian/Gold/Red).

Uses GTK3 + GtkSourceView (4 or 3.0) for syntax highlighting and line numbers,
with automatic fallback to pure Gtk.TextView so it always launches instantaneously.
"""

from __future__ import annotations

import os
import shlex
import shutil
import subprocess
import sys

import gi
gi.require_version("Gtk", "3.0")

SOURCE_VER = None
for _sv in ("4", "3.0"):
    try:
        gi.require_version("GtkSource", _sv)
        SOURCE_VER = _sv
        break
    except ValueError:
        continue

from gi.repository import Gdk, Gtk, Pango

if SOURCE_VER is not None:
    from gi.repository import GtkSource  # type: ignore
else:
    GtkSource = None  # type: ignore

NOTEPAD_CSS = b"""
window, box, notebook {
    background-color: #0b0b10;
    color: #f0eee9;
}
textview, textview text {
    background-color: #0e0f15;
    color: #e8e6e0;
    caret-color: #d4a43a;
    selection-background-color: #3a2d13;
    selection-color: #f8e2a0;
}
button {
    background-color: #16161f;
    color: #f0eee9;
    border: 1px solid #2c2c3a;
    border-radius: 5px;
    padding: 3px 9px;
}
button:hover {
    border-color: #d4a43a;
    color: #d4a43a;
}
entry {
    background-color: #14141d;
    color: #f0eee9;
    border: 1px solid #2f2f3d;
    border-radius: 5px;
    padding: 3px 8px;
}
"""


class NoteTab:
    def __init__(self, filepath: str | None = None) -> None:
        self.filepath = filepath
        self.modified = False

        self.scroll = Gtk.ScrolledWindow()
        self.scroll.set_policy(Gtk.PolicyType.AUTOMATIC, Gtk.PolicyType.AUTOMATIC)

        if GtkSource is not None:
            self.buf = GtkSource.Buffer()
            self.view = GtkSource.View.new_with_buffer(self.buf)
            self.view.set_show_line_numbers(True)
            self.view.set_highlight_current_line(True)
            self.view.set_auto_indent(True)
            self.view.set_indent_on_tab(True)
            self.view.set_tab_width(4)
            self.view.set_insert_spaces_in_tab(True)
            try:
                sm = GtkSource.StyleSchemeManager.get_default()
                for scheme_id in ("oblivion", "cobalt", "kate", "classic"):
                    scheme = sm.get_scheme(scheme_id)
                    if scheme is not None:
                        self.buf.set_style_scheme(scheme)
                        break
            except Exception:
                pass
        else:
            self.buf = Gtk.TextBuffer()
            self.view = Gtk.TextView.new_with_buffer(self.buf)

        self.view.set_left_margin(10)
        self.view.set_right_margin(10)
        self.view.set_top_margin(8)
        self.view.set_bottom_margin(8)
        self.view.set_monospace(True)
        self.view.set_wrap_mode(Gtk.WrapMode.WORD_CHAR)
        self.scroll.add(self.view)


class DarkosNotepad(Gtk.Window):
    def __init__(self, initial_files: list[str]) -> None:
        super().__init__(title="DARKOS NotePad")
        self.set_default_size(860, 560)
        self.font_size = 11
        self.tabs: dict[Gtk.Widget, NoteTab] = {}
        self.wrap_enabled = True

        self._apply_css()
        self._build_ui()

        if initial_files:
            for p in initial_files:
                if os.path.isfile(p):
                    self.open_path(p)
        if not self.tabs:
            self.new_tab()

    def _apply_css(self) -> None:
        provider = Gtk.CssProvider()
        provider.load_from_data(NOTEPAD_CSS)
        screen = Gdk.Screen.get_default()
        if screen is not None:
            Gtk.StyleContext.add_provider_for_screen(
                screen, provider, Gtk.STYLE_PROVIDER_PRIORITY_APPLICATION
            )

    def _build_ui(self) -> None:
        root = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=0)
        self.add(root)

        # Toolbar
        bar = Gtk.Box(orientation=Gtk.Orientation.HORIZONTAL, spacing=5)
        bar.set_border_width(6)
        for label, cb, tip in [
            ("New", lambda _b: self.new_tab(), "New File (Ctrl+N)"),
            ("Open", lambda _b: self.open_dialog(), "Open File (Ctrl+O)"),
            ("Save", lambda _b: self.save_current(), "Save File (Ctrl+S)"),
            ("Save As", lambda _b: self.save_current(save_as=True), "Save As"),
            ("Find", lambda _b: self._toggle_find(), "Find Text (Ctrl+F)"),
            ("Wrap", lambda _b: self._toggle_wrap(), "Toggle Word Wrap"),
            ("A−", lambda _b: self._change_font(-1), "Zoom Out"),
            ("A+", lambda _b: self._change_font(1), "Zoom In"),
            ("▶ Run", lambda _b: self._run_in_terminal(), "Run Bash/Python file in Terminal"),
        ]:
            btn = Gtk.Button(label=label)
            btn.set_tooltip_text(tip)
            btn.connect("clicked", cb)
            bar.pack_start(btn, False, False, 0)
        root.pack_start(bar, False, False, 0)

        # Find bar (collapsible)
        self.find_bar = Gtk.Box(orientation=Gtk.Orientation.HORIZONTAL, spacing=6)
        self.find_bar.set_border_width(5)
        self.find_bar.set_no_show_all(True)
        self.find_entry = Gtk.Entry()
        self.find_entry.set_placeholder_text("Find text...")
        self.find_entry.connect("activate", lambda _e: self._find_next())
        self.find_bar.pack_start(self.find_entry, True, True, 0)
        fbtn = Gtk.Button(label="Next")
        fbtn.connect("clicked", lambda _b: self._find_next())
        self.find_bar.pack_start(fbtn, False, False, 0)
        cbtn = Gtk.Button(label="✕")
        cbtn.connect("clicked", lambda _b: self.find_bar.hide())
        self.find_bar.pack_start(cbtn, False, False, 0)
        root.pack_start(self.find_bar, False, False, 0)

        # Notebook tabs
        self.notebook = Gtk.Notebook()
        self.notebook.set_scrollable(True)
        self.notebook.connect("switch-page", self._on_tab_switch)
        root.pack_start(self.notebook, True, True, 0)

        # Status bar
        status = Gtk.Box(orientation=Gtk.Orientation.HORIZONTAL, spacing=12)
        status.set_border_width(4)
        self.status_lbl = Gtk.Label(label="Ready", xalign=0)
        self.status_lbl.set_ellipsize(3)
        status.pack_start(self.status_lbl, True, True, 0)
        self.pos_lbl = Gtk.Label(label="Ln 1, Col 1  |  0 chars  |  UTF-8")
        status.pack_end(self.pos_lbl, False, False, 0)
        root.pack_start(status, False, False, 0)

        self.connect("key-press-event", self._on_key_press)

    def _apply_font(self, tab: NoteTab) -> None:
        desc = Pango.FontDescription(f"Monospace {self.font_size}")
        tab.view.override_font(desc)

    def new_tab(self, filepath: str | None = None, content: str = "") -> NoteTab:
        tab = NoteTab(filepath=filepath)
        self._apply_font(tab)
        tab.view.set_wrap_mode(Gtk.WrapMode.WORD_CHAR if self.wrap_enabled else Gtk.WrapMode.NONE)

        if content:
            tab.buf.set_text(content)
            tab.modified = False
        if filepath and GtkSource is not None:
            try:
                lm = GtkSource.LanguageManager.get_default()
                lang = lm.guess_language(filepath, None)
                if lang is not None:
                    tab.buf.set_language(lang)
            except Exception:
                pass

        tab_hdr = Gtk.Box(orientation=Gtk.Orientation.HORIZONTAL, spacing=6)
        title = os.path.basename(filepath) if filepath else "Untitled"
        tab_lbl = Gtk.Label(label=title)
        tab_hdr.pack_start(tab_lbl, False, False, 0)
        close_btn = Gtk.Button(label="×")
        close_btn.set_relief(Gtk.ReliefStyle.NONE)
        close_btn.connect("clicked", self._close_tab, tab.scroll)
        tab_hdr.pack_start(close_btn, False, False, 0)
        tab_hdr.show_all()

        tab.buf.connect("changed", self._on_changed, tab, tab_lbl)
        tab.buf.connect("mark-set", lambda *_a, t=tab: self._update_cursor_info(t))

        self.tabs[tab.scroll] = tab
        idx = self.notebook.append_page(tab.scroll, tab_hdr)
        tab.scroll.show_all()
        self.notebook.set_current_page(idx)
        self._update_cursor_info(tab)
        return tab

    def _current_tab(self) -> NoteTab | None:
        idx = self.notebook.get_current_page()
        if idx < 0:
            return None
        w = self.notebook.get_nth_page(idx)
        return self.tabs.get(w)

    def _close_tab(self, _btn: Gtk.Button, scroll: Gtk.Widget) -> None:
        idx = self.notebook.page_num(scroll)
        if idx >= 0:
            self.notebook.remove_page(idx)
            self.tabs.pop(scroll, None)
        if self.notebook.get_n_pages() == 0:
            self.new_tab()

    def _on_changed(self, _buf, tab: NoteTab, lbl: Gtk.Label) -> None:
        tab.modified = True
        name = os.path.basename(tab.filepath) if tab.filepath else "Untitled"
        lbl.set_text(f"• {name}")
        self._update_cursor_info(tab)

    def _on_tab_switch(self, _nb, scroll: Gtk.Widget, _idx: int) -> None:
        tab = self.tabs.get(scroll)
        if tab:
            self._update_cursor_info(tab)
            self.set_title(f"{os.path.basename(tab.filepath) if tab.filepath else 'Untitled'} — DARKOS NotePad")

    def _update_cursor_info(self, tab: NoteTab) -> None:
        try:
            it = tab.buf.get_iter_at_mark(tab.buf.get_insert())
            ln = it.get_line() + 1
            col = it.get_line_offset() + 1
            chars = tab.buf.get_char_count()
            lines = tab.buf.get_line_count()
            self.pos_lbl.set_text(f"Ln {ln}, Col {col}  |  {lines} lines, {chars} chars  |  UTF-8")
        except Exception:
            pass

    def open_dialog(self) -> None:
        dlg = Gtk.FileChooserDialog(
            title="Open File", parent=self, action=Gtk.FileChooserAction.OPEN
        )
        dlg.add_buttons(Gtk.STOCK_CANCEL, Gtk.ResponseType.CANCEL, Gtk.STOCK_OPEN, Gtk.ResponseType.OK)
        if dlg.run() == Gtk.ResponseType.OK:
            path = dlg.get_filename()
            if path:
                self.open_path(path)
        dlg.destroy()

    def open_path(self, path: str) -> None:
        try:
            with open(path, "r", encoding="utf-8", errors="replace") as f:
                data = f.read()
            self.new_tab(filepath=path, content=data)
            self.status_lbl.set_text(f"Opened: {path}")
        except Exception as exc:
            self.status_lbl.set_text(f"Error opening file: {exc}")

    def save_current(self, save_as: bool = False) -> None:
        tab = self._current_tab()
        if tab is None:
            return
        path = tab.filepath
        if save_as or not path:
            dlg = Gtk.FileChooserDialog(
                title="Save File", parent=self, action=Gtk.FileChooserAction.SAVE
            )
            dlg.set_do_overwrite_confirmation(True)
            dlg.add_buttons(Gtk.STOCK_CANCEL, Gtk.ResponseType.CANCEL, Gtk.STOCK_SAVE, Gtk.ResponseType.OK)
            if path:
                dlg.set_filename(path)
            else:
                dlg.set_current_name("note.txt")
            res = dlg.run()
            path = dlg.get_filename() if res == Gtk.ResponseType.OK else None
            dlg.destroy()
            if not path:
                return
        try:
            s, e = tab.buf.get_bounds()
            text = tab.buf.get_text(s, e, True)
            with open(path, "w", encoding="utf-8") as f:
                f.write(text)
            tab.filepath = path
            tab.modified = False
            hdr = self.notebook.get_tab_label(tab.scroll)
            if isinstance(hdr, Gtk.Box):
                children = hdr.get_children()
                if children and isinstance(children[0], Gtk.Label):
                    children[0].set_text(os.path.basename(path))
            if GtkSource is not None:
                lm = GtkSource.LanguageManager.get_default()
                lang = lm.guess_language(path, None)
                if lang is not None:
                    tab.buf.set_language(lang)
            self.status_lbl.set_text(f"Saved: {path}")
            self.set_title(f"{os.path.basename(path)} — DARKOS NotePad")
        except Exception as exc:
            self.status_lbl.set_text(f"Save error: {exc}")

    def _toggle_find(self) -> None:
        if self.find_bar.is_visible():
            self.find_bar.hide()
        else:
            self.find_bar.show_all()
            self.find_entry.grab_focus()

    def _find_next(self) -> None:
        tab = self._current_tab()
        needle = self.find_entry.get_text()
        if tab is None or not needle:
            return
        start = tab.buf.get_iter_at_mark(tab.buf.get_insert())
        found = start.forward_search(needle, Gtk.TextSearchFlags.CASE_INSENSITIVE, None)
        if not found:
            s0 = tab.buf.get_start_iter()
            found = s0.forward_search(needle, Gtk.TextSearchFlags.CASE_INSENSITIVE, None)
        if found:
            ms, me = found
            tab.buf.select_range(ms, me)
            tab.view.scroll_to_iter(ms, 0.2, False, 0, 0)
            self.status_lbl.set_text(f"Found: {needle}")
        else:
            self.status_lbl.set_text(f"Not found: {needle}")

    def _toggle_wrap(self) -> None:
        self.wrap_enabled = not self.wrap_enabled
        mode = Gtk.WrapMode.WORD_CHAR if self.wrap_enabled else Gtk.WrapMode.NONE
        for t in self.tabs.values():
            t.view.set_wrap_mode(mode)
        self.status_lbl.set_text(f"Word Wrap: {'ON' if self.wrap_enabled else 'OFF'}")

    def _change_font(self, delta: int) -> None:
        self.font_size = max(8, min(24, self.font_size + delta))
        for t in self.tabs.values():
            self._apply_font(t)
        self.status_lbl.set_text(f"Font Size: {self.font_size}pt")

    def _run_in_terminal(self) -> None:
        tab = self._current_tab()
        if tab is None:
            return
        if not tab.filepath or tab.modified:
            self.save_current()
        if not tab.filepath:
            return
        quoted = shlex.quote(tab.filepath)
        if tab.filepath.endswith(".py"):
            cmd = f"python3 {quoted}; echo; read -p 'Press Enter...' _"
        else:
            cmd = f"bash {quoted}; echo; read -p 'Press Enter...' _"
        if shutil.which("xfce4-terminal"):
            subprocess.Popen(["xfce4-terminal", "-e", f"bash -c {shlex.quote(cmd)}"])
        else:
            self.status_lbl.set_text("xfce4-terminal not found.")

    def _on_key_press(self, _win, event) -> bool:
        ctrl = bool(event.state & Gdk.ModifierType.CONTROL_MASK)
        if ctrl and event.keyval == Gdk.KEY_s:
            self.save_current()
            return True
        if ctrl and event.keyval == Gdk.KEY_o:
            self.open_dialog()
            return True
        if ctrl and event.keyval == Gdk.KEY_n:
            self.new_tab()
            return True
        if ctrl and event.keyval == Gdk.KEY_f:
            self._toggle_find()
            return True
        return False


def main() -> None:
    win = DarkosNotepad(sys.argv[1:])
    win.connect("destroy", Gtk.main_quit)
    win.show_all()
    Gtk.main()


if __name__ == "__main__":
    main()
