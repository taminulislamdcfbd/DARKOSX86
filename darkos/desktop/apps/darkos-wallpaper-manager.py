#!/usr/bin/env python3
"""DARKOS Wallpaper Manager — Instant Wallpaper Switcher & Custom Image Importer."""

from __future__ import annotations

import os
import shutil
import subprocess

import gi
gi.require_version("Gtk", "3.0")
from gi.repository import GdkPixbuf, Gtk

SYS_DIR = "/usr/share/backgrounds/darkos"
USER_DIR = os.path.expanduser("~/.local/share/backgrounds/darkos")
CONF_FILE = os.path.expanduser("~/.config/darkos/wallpaper.conf")
DEFAULT_WALL = "/usr/share/backgrounds/darkos/wallpaper.png"

STYLES = [
    (5, "Zoom / Fill (Recommended)"),
    (4, "Scaled (Fit Screen)"),
    (3, "Stretched"),
    (1, "Centered"),
    (2, "Tiled"),
]


def _apply_wallpaper(path: str, style_id: int) -> None:
    os.makedirs(os.path.dirname(CONF_FILE), exist_ok=True)
    with open(CONF_FILE, "w", encoding="utf-8") as f:
        f.write(f"WALLPAPER={path}\nSTYLE={style_id}\n")

    if not shutil.which("xfconf-query"):
        return

    try:
        props = subprocess.check_output(
            ["xfconf-query", "-c", "xfce4-desktop", "-l"],
            text=True,
            stderr=subprocess.DEVNULL,
        ).splitlines()
    except Exception:
        props = []

    updated_any = False
    for prop in props:
        if prop.endswith("last-image") or prop.endswith("image-path"):
            subprocess.run(
                ["xfconf-query", "-c", "xfce4-desktop", "-p", prop, "-s", path],
                stderr=subprocess.DEVNULL,
                check=False,
            )
            updated_any = True
        elif prop.endswith("image-style"):
            subprocess.run(
                ["xfconf-query", "-c", "xfce4-desktop", "-p", prop, "-s", str(style_id)],
                stderr=subprocess.DEVNULL,
                check=False,
            )

    for mon in ("monitor0", "monitorLVDS-1", "monitorLVDS1", "monitorVGA-1", "monitorVirtual1"):
        base = f"/backdrop/screen0/{mon}/workspace0"
        subprocess.run(
            ["xfconf-query", "-c", "xfce4-desktop", "-p", f"{base}/last-image", "-n", "-t", "string", "-s", path],
            stderr=subprocess.DEVNULL,
            check=False,
        )
        subprocess.run(
            ["xfconf-query", "-c", "xfce4-desktop", "-p", f"{base}/image-style", "-n", "-t", "int", "-s", str(style_id)],
            stderr=subprocess.DEVNULL,
            check=False,
        )

    if updated_any and shutil.which("xfdesktop"):
        subprocess.Popen(["xfdesktop", "--reload"], stderr=subprocess.DEVNULL, stdout=subprocess.DEVNULL)


def _list_wallpapers() -> list[str]:
    found: list[str] = []
    exts = (".png", ".jpg", ".jpeg", ".webp", ".bmp")
    for folder in (SYS_DIR, USER_DIR):
        if not os.path.isdir(folder):
            continue
        for name in sorted(os.listdir(folder)):
            if name.lower().endswith(exts):
                full = os.path.join(folder, name)
                if full not in found:
                    found.append(full)
    return found


class DarkosWallpaperManager(Gtk.Window):
    def __init__(self) -> None:
        super().__init__(title="DARKOS Wallpaper Manager")
        self.set_default_size(680, 500)
        self.set_border_width(14)

        self.selected_path: str = DEFAULT_WALL
        os.makedirs(USER_DIR, exist_ok=True)
        self._build_ui()
        self._reload_gallery()

    def _build_ui(self) -> None:
        root = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=12)
        self.add(root)

        title = Gtk.Label()
        title.set_markup(
            "<span size='large' weight='bold' foreground='#60cdff'>Wallpaper &amp; Personalization</span>\n"
            "<span size='small' foreground='#9aa5b8'>Choose a built-in wallpaper or pick any PNG/JPG image from your computer</span>"
        )
        title.set_xalign(0)
        root.pack_start(title, False, False, 0)

        # Gallery scroll view
        scroll = Gtk.ScrolledWindow()
        scroll.set_policy(Gtk.PolicyType.NEVER, Gtk.PolicyType.AUTOMATIC)
        scroll.set_vexpand(True)
        root.pack_start(scroll, True, True, 0)

        self.flow = Gtk.FlowBox()
        self.flow.set_valign(Gtk.Align.START)
        self.flow.set_max_children_per_line(3)
        self.flow.set_min_children_per_line(2)
        self.flow.set_selection_mode(Gtk.SelectionMode.SINGLE)
        self.flow.set_column_spacing(10)
        self.flow.set_row_spacing(10)
        self.flow.connect("child-activated", self._on_child_selected)
        scroll.add(self.flow)

        # Bottom controls
        controls = Gtk.Box(orientation=Gtk.Orientation.HORIZONTAL, spacing=10)
        root.pack_start(controls, False, False, 0)

        self.style_combo = Gtk.ComboBoxText()
        for sid, label in STYLES:
            self.style_combo.append(str(sid), label)
        self.style_combo.set_active(0)
        controls.pack_start(self.style_combo, False, False, 0)

        browse_btn = Gtk.Button(label="Browse Image...")
        browse_btn.connect("clicked", self._browse_image)
        controls.pack_start(browse_btn, False, False, 0)

        reset_btn = Gtk.Button(label="Reset Default")
        reset_btn.connect("clicked", self._reset_default)
        controls.pack_start(reset_btn, False, False, 0)

        apply_btn = Gtk.Button(label="Apply Wallpaper")
        apply_btn.get_style_context().add_class("suggested-action")
        apply_btn.connect("clicked", self._apply_clicked)
        controls.pack_end(apply_btn, False, False, 0)

        self.status_lbl = Gtk.Label(xalign=0)
        self.status_lbl.set_ellipsize(3)
        root.pack_start(self.status_lbl, False, False, 0)

    def _reload_gallery(self) -> None:
        for child in self.flow.get_children():
            self.flow.remove(child)

        paths = _list_wallpapers()
        for p in paths:
            card = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=4)
            card.set_border_width(6)
            try:
                pix = GdkPixbuf.Pixbuf.new_from_file_at_scale(p, 190, 108, True)
                img = Gtk.Image.new_from_pixbuf(pix)
            except Exception:
                img = Gtk.Image.new_from_icon_name("image-missing", Gtk.IconSize.DIALOG)
            lbl = Gtk.Label(label=os.path.basename(p))
            lbl.set_ellipsize(3)
            card.pack_start(img, False, False, 0)
            card.pack_start(lbl, False, False, 0)
            card.wallpaper_path = p  # type: ignore[attr-defined]
            self.flow.add(card)
        self.flow.show_all()

    def _on_child_selected(self, _fb: Gtk.FlowBox, child: Gtk.FlowBoxChild) -> None:
        inner = child.get_child()
        path = getattr(inner, "wallpaper_path", DEFAULT_WALL)
        self.selected_path = path
        self.status_lbl.set_text(f"Selected: {path}")

    def _browse_image(self, _btn: Gtk.Button) -> None:
        dlg = Gtk.FileChooserDialog(
            title="Select Wallpaper Image",
            parent=self,
            action=Gtk.FileChooserAction.OPEN,
        )
        dlg.add_buttons(
            Gtk.STOCK_CANCEL, Gtk.ResponseType.CANCEL,
            Gtk.STOCK_OPEN, Gtk.ResponseType.OK,
        )
        flt = Gtk.FileFilter()
        flt.set_name("Images (PNG, JPG, WEBP, BMP)")
        for pat in ("*.png", "*.jpg", "*.jpeg", "*.webp", "*.bmp", "*.PNG", "*.JPG"):
            flt.add_pattern(pat)
        dlg.add_filter(flt)

        if dlg.run() == Gtk.ResponseType.OK:
            src = dlg.get_filename()
            if src and os.path.isfile(src):
                dest = os.path.join(USER_DIR, os.path.basename(src))
                if os.path.abspath(src) != os.path.abspath(dest):
                    shutil.copy2(src, dest)
                self.selected_path = dest
                self._reload_gallery()
                style_id = int(self.style_combo.get_active_id() or "5")
                _apply_wallpaper(dest, style_id)
                self.status_lbl.set_text(f"Applied custom wallpaper: {os.path.basename(dest)}")
        dlg.destroy()

    def _reset_default(self, _btn: Gtk.Button) -> None:
        if os.path.isfile(DEFAULT_WALL):
            self.selected_path = DEFAULT_WALL
            style_id = int(self.style_combo.get_active_id() or "5")
            _apply_wallpaper(DEFAULT_WALL, style_id)
            self.status_lbl.set_text("Reset to Captain X DarkRoot default wallpaper.")

    def _apply_clicked(self, _btn: Gtk.Button) -> None:
        if os.path.isfile(self.selected_path):
            style_id = int(self.style_combo.get_active_id() or "5")
            _apply_wallpaper(self.selected_path, style_id)
            self.status_lbl.set_text(f"Wallpaper applied: {os.path.basename(self.selected_path)}")


def main() -> None:
    win = DarkosWallpaperManager()
    win.connect("destroy", Gtk.main_quit)
    win.show_all()
    Gtk.main()


if __name__ == "__main__":
    main()
