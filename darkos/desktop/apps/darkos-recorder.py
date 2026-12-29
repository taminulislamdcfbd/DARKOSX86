#!/usr/bin/env python3
"""DARKOS Studio — Lightweight OBS-Style Screen Recorder for 32-bit x86.

Uses real ffmpeg (x11grab + optional PulseAudio) instead of OBS Studio because
OBS Studio requires OpenGL 3.3+, while older laptops like HP Compaq nx7300
(Intel GMA 950) only support OpenGL 1.4/2.1.
"""

from __future__ import annotations

import datetime
import os
import re
import shutil
import signal
import subprocess
import time

import gi
gi.require_version("Gtk", "3.0")
from gi.repository import Gdk, GLib, Gtk

OUT_DIR = os.path.expanduser("~/Videos/DARKOS-Recordings")


def _detect_screen_size() -> tuple[int, int]:
    try:
        display = Gdk.Display.get_default()
        if display is not None:
            mon = display.get_primary_monitor() or display.get_monitor(0)
            if mon is not None:
                geo = mon.get_geometry()
                return max(320, geo.width), max(240, geo.height)
    except Exception:
        pass
    try:
        out = subprocess.check_output(["xrandr", "--current"], text=True, stderr=subprocess.DEVNULL)
        m = re.search(r"current\s+(\d+)\s+x\s+(\d+)", out)
        if m:
            return int(m.group(1)), int(m.group(2))
    except Exception:
        pass
    return 1024, 768


def _list_audio_sources() -> list[tuple[str, str]]:
    sources: list[tuple[str, str]] = [("none", "No Audio (Fastest CPU)")]
    if not shutil.which("pactl"):
        return sources
    try:
        out = subprocess.check_output(
            ["pactl", "list", "short", "sources"], text=True, stderr=subprocess.DEVNULL
        )
        for line in out.splitlines():
            parts = line.split("\t")
            if len(parts) < 2:
                continue
            name = parts[1].strip()
            if name.endswith(".monitor"):
                sources.append((name, f"Desktop Audio ({name[:28]})"))
            else:
                sources.append((name, f"Microphone ({name[:28]})"))
    except Exception:
        sources.append(("default", "Default Audio Input"))
    return sources


class DarkosRecorder(Gtk.Window):
    def __init__(self) -> None:
        super().__init__(title="DARKOS Studio — Screen Recorder")
        self.set_default_size(560, 480)
        self.set_border_width(14)

        self.proc: subprocess.Popen[bytes] | None = None
        self.start_ts: float = 0.0
        self.output_file: str = ""
        self.timer_id: int | None = None
        self.screen_w, self.screen_h = _detect_screen_size()
        self.region_xywh: tuple[int, int, int, int] = (0, 0, self.screen_w, self.screen_h)

        os.makedirs(OUT_DIR, exist_ok=True)
        self._build_ui()

    def _build_ui(self) -> None:
        root = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=12)
        self.add(root)

        # Header banner
        hdr = Gtk.Box(orientation=Gtk.Orientation.HORIZONTAL, spacing=10)
        title = Gtk.Label()
        title.set_markup(
            "<span size='large' weight='bold' foreground='#d4a43a'>DARKOS Studio Recorder</span>\n"
            "<span size='small' foreground='#a8a29e'>OBS-style lightweight ffmpeg recorder tuned for 32-bit x86 &amp; Intel GMA 950</span>"
        )
        title.set_xalign(0)
        hdr.pack_start(title, True, True, 0)
        root.pack_start(hdr, False, False, 0)

        # Status & timer box
        status_frame = Gtk.Frame()
        status_box = Gtk.Box(orientation=Gtk.Orientation.HORIZONTAL, spacing=14)
        status_box.set_border_width(12)
        status_frame.add(status_box)

        self.status_lbl = Gtk.Label()
        self.status_lbl.set_markup("<span weight='bold' foreground='#a8a29e'>● IDLE</span>")
        self.status_lbl.set_xalign(0)
        status_box.pack_start(self.status_lbl, True, True, 0)

        self.timer_lbl = Gtk.Label()
        self.timer_lbl.set_markup("<span size='x-large' weight='bold' font_family='monospace'>00:00:00</span>")
        status_box.pack_start(self.timer_lbl, False, False, 0)

        self.size_lbl = Gtk.Label(label="0.0 MB")
        status_box.pack_start(self.size_lbl, False, False, 0)
        root.pack_start(status_frame, False, False, 0)

        # Controls grid
        grid = Gtk.Grid(column_spacing=12, row_spacing=10)
        root.pack_start(grid, True, True, 0)

        # Capture Mode
        grid.attach(Gtk.Label(label="Capture Area:", xalign=0), 0, 0, 1, 1)
        self.mode_combo = Gtk.ComboBoxText()
        self.mode_combo.append("full", f"Full Screen ({self.screen_w}x{self.screen_h})")
        self.mode_combo.append("region", "Custom Region (Select Area)")
        self.mode_combo.set_active(0)
        self.mode_combo.connect("changed", self._on_mode_changed)
        grid.attach(self.mode_combo, 1, 0, 1, 1)

        self.region_btn = Gtk.Button(label="Pick Region / Window")
        self.region_btn.connect("clicked", self._pick_region)
        self.region_btn.set_sensitive(False)
        grid.attach(self.region_btn, 2, 0, 1, 1)

        # Audio Source
        grid.attach(Gtk.Label(label="Audio Source:", xalign=0), 0, 1, 1, 1)
        self.audio_combo = Gtk.ComboBoxText()
        for src_id, label in _list_audio_sources():
            self.audio_combo.append(src_id, label)
        self.audio_combo.set_active(0)
        grid.attach(self.audio_combo, 1, 1, 2, 1)

        # FPS
        grid.attach(Gtk.Label(label="Frame Rate (FPS):", xalign=0), 0, 2, 1, 1)
        self.fps_combo = Gtk.ComboBoxText()
        self.fps_combo.append("15", "15 FPS (Smoothest on nx7300)")
        self.fps_combo.append("20", "20 FPS (Balanced)")
        self.fps_combo.append("24", "24 FPS (Standard)")
        self.fps_combo.append("30", "30 FPS (Higher CPU)")
        self.fps_combo.set_active(0)
        grid.attach(self.fps_combo, 1, 2, 2, 1)

        # Quality / Preset
        grid.attach(Gtk.Label(label="Quality / CPU:", xalign=0), 0, 3, 1, 1)
        self.preset_combo = Gtk.ComboBoxText()
        self.preset_combo.append("ultrafast:28", "Fast / Low CPU (Recommended)")
        self.preset_combo.append("veryfast:24", "Balanced Quality")
        self.preset_combo.append("faster:20", "High Quality (Heavy CPU)")
        self.preset_combo.set_active(0)
        grid.attach(self.preset_combo, 1, 3, 2, 1)

        # Container format
        grid.attach(Gtk.Label(label="Video Format:", xalign=0), 0, 4, 1, 1)
        self.fmt_combo = Gtk.ComboBoxText()
        self.fmt_combo.append("mkv", "MKV (Crash-Safe, Recommended)")
        self.fmt_combo.append("mp4", "MP4 (Universal Playback)")
        self.fmt_combo.set_active(0)
        grid.attach(self.fmt_combo, 1, 4, 2, 1)

        # Mouse cursor toggle
        self.cursor_chk = Gtk.CheckButton(label="Show Mouse Cursor in Recording")
        self.cursor_chk.set_active(True)
        grid.attach(self.cursor_chk, 1, 5, 2, 1)

        # Saved path label
        self.path_lbl = Gtk.Label(xalign=0)
        self.path_lbl.set_ellipsize(3)
        self.path_lbl.set_markup(f"<span size='small' foreground='#a8a29e'>Output Folder: {GLib.markup_escape_text(OUT_DIR)}</span>")
        root.pack_start(self.path_lbl, False, False, 0)

        # Action buttons
        btn_row = Gtk.Box(orientation=Gtk.Orientation.HORIZONTAL, spacing=10)
        self.rec_btn = Gtk.Button(label="● Start Recording")
        self.rec_btn.get_style_context().add_class("destructive-action")
        self.rec_btn.connect("clicked", self._toggle_recording)
        btn_row.pack_start(self.rec_btn, True, True, 0)

        self.shot_btn = Gtk.Button(label="Screenshot")
        self.shot_btn.connect("clicked", self._take_screenshot)
        btn_row.pack_start(self.shot_btn, False, False, 0)

        self.folder_btn = Gtk.Button(label="Open Videos")
        self.folder_btn.connect("clicked", self._open_folder)
        btn_row.pack_start(self.folder_btn, False, False, 0)

        root.pack_start(btn_row, False, False, 0)

        self.connect("delete-event", self._on_close)

    def _on_mode_changed(self, _combo: Gtk.ComboBoxText) -> None:
        is_region = self.mode_combo.get_active_id() == "region"
        self.region_btn.set_sensitive(is_region)
        if not is_region:
            self.region_xywh = (0, 0, self.screen_w, self.screen_h)

    def _pick_region(self, _btn: Gtk.Button) -> None:
        if shutil.which("slop"):
            try:
                out = subprocess.check_output(
                    ["slop", "-f", "%x %y %w %h"], text=True, stderr=subprocess.DEVNULL
                ).strip()
                x, y, w, h = [int(v) for v in out.split()]
                w = max(64, w - (w % 2))
                h = max(64, h - (h % 2))
                self.region_xywh = (x, y, w, h)
                self.region_btn.set_label(f"{w}x{h} @ {x},{y}")
                return
            except Exception:
                pass
        if shutil.which("xwininfo"):
            try:
                out = subprocess.check_output(["xwininfo"], text=True, stderr=subprocess.DEVNULL)
                ax = re.search(r"Absolute upper-left X:\s+(\d+)", out)
                ay = re.search(r"Absolute upper-left Y:\s+(\d+)", out)
                aw = re.search(r"Width:\s+(\d+)", out)
                ah = re.search(r"Height:\s+(\d+)", out)
                if ax and ay and aw and ah:
                    x, y = int(ax.group(1)), int(ay.group(1))
                    w = max(64, int(aw.group(1)) & ~1)
                    h = max(64, int(ah.group(1)) & ~1)
                    self.region_xywh = (x, y, w, h)
                    self.region_btn.set_label(f"{w}x{h} @ {x},{y}")
                    return
            except Exception:
                pass
        self._info("Region selector (slop/xwininfo) is unavailable; using full screen.")

    def _toggle_recording(self, _btn: Gtk.Button) -> None:
        if self.proc is None:
            self._start_recording()
        else:
            self._stop_recording()

    def _start_recording(self) -> None:
        if not shutil.which("ffmpeg"):
            self._info("ffmpeg is not installed. Install ffmpeg via DARKOS STORE first.", Gtk.MessageType.ERROR)
            return

        os.makedirs(OUT_DIR, exist_ok=True)
        fmt = self.fmt_combo.get_active_id() or "mkv"
        stamp = datetime.datetime.now().strftime("%Y-%m-%d_%H-%M-%S")
        self.output_file = os.path.join(OUT_DIR, f"DARKOS_{stamp}.{fmt}")

        display = os.environ.get("DISPLAY", ":0.0")
        fps = self.fps_combo.get_active_id() or "15"
        preset, crf = (self.preset_combo.get_active_id() or "ultrafast:28").split(":")
        draw_mouse = "1" if self.cursor_chk.get_active() else "0"
        audio_src = self.audio_combo.get_active_id() or "none"

        if self.mode_combo.get_active_id() == "region":
            x, y, w, h = self.region_xywh
        else:
            x, y, w, h = 0, 0, self.screen_w & ~1, self.screen_h & ~1

        cmd = [
            "ffmpeg", "-y", "-hide_banner", "-loglevel", "error",
            "-f", "x11grab",
            "-draw_mouse", draw_mouse,
            "-framerate", fps,
            "-video_size", f"{w}x{h}",
            "-i", f"{display}+{x},{y}",
        ]
        if audio_src != "none":
            cmd.extend(["-f", "pulse", "-i", audio_src, "-c:a", "aac", "-b:a", "96k"])

        cmd.extend([
            "-c:v", "libx264",
            "-preset", preset,
            "-crf", crf,
            "-pix_fmt", "yuv420p",
            "-threads", "0",
            self.output_file,
        ])

        try:
            self.proc = subprocess.Popen(
                cmd, stdin=subprocess.PIPE, stdout=subprocess.DEVNULL, stderr=subprocess.PIPE
            )
        except Exception as exc:
            self._info(f"Failed to start ffmpeg:\n{exc}", Gtk.MessageType.ERROR)
            self.proc = None
            return

        self.start_ts = time.monotonic()
        self.rec_btn.set_label("■ Stop Recording")
        self.status_lbl.set_markup("<span weight='bold' foreground='#c43030'>● RECORDING</span>")
        self.path_lbl.set_markup(
            f"<span size='small' foreground='#d4a43a'>Saving: {GLib.markup_escape_text(self.output_file)}</span>"
        )
        self.timer_id = GLib.timeout_add(500, self._tick)

    def _stop_recording(self) -> None:
        if self.timer_id is not None:
            GLib.source_remove(self.timer_id)
            self.timer_id = None

        proc = self.proc
        self.proc = None
        if proc is not None and proc.poll() is None:
            try:
                if proc.stdin:
                    proc.stdin.write(b"q\n")
                    proc.stdin.flush()
                proc.wait(timeout=6)
            except Exception:
                try:
                    proc.send_signal(signal.SIGINT)
                    proc.wait(timeout=4)
                except Exception:
                    proc.kill()

        self.rec_btn.set_label("● Start Recording")
        self.status_lbl.set_markup("<span weight='bold' foreground='#d4a43a'>● SAVED</span>")
        if os.path.exists(self.output_file):
            mb = os.path.getsize(self.output_file) / (1024 * 1024)
            self.size_lbl.set_text(f"{mb:.1f} MB")

    def _tick(self) -> bool:
        if self.proc is None:
            return False
        if self.proc.poll() is not None:
            err = ""
            if self.proc.stderr:
                err = self.proc.stderr.read().decode("utf-8", errors="ignore").strip()
            self._stop_recording()
            if err:
                self._info(f"Recording stopped unexpectedly:\n{err}", Gtk.MessageType.ERROR)
            return False

        elapsed = int(time.monotonic() - self.start_ts)
        h, rem = divmod(elapsed, 3600)
        m, s = divmod(rem, 60)
        self.timer_lbl.set_markup(
            f"<span size='x-large' weight='bold' font_family='monospace'>{h:02d}:{m:02d}:{s:02d}</span>"
        )
        if os.path.exists(self.output_file):
            mb = os.path.getsize(self.output_file) / (1024 * 1024)
            self.size_lbl.set_text(f"{mb:.1f} MB")
        return True

    def _take_screenshot(self, _btn: Gtk.Button) -> None:
        if shutil.which("xfce4-screenshooter"):
            subprocess.Popen(["xfce4-screenshooter"])
        else:
            self._info("xfce4-screenshooter is not installed.")

    def _open_folder(self, _btn: Gtk.Button) -> None:
        os.makedirs(OUT_DIR, exist_ok=True)
        subprocess.Popen(["xdg-open", OUT_DIR])

    def _on_close(self, _win: Gtk.Widget, _evt: Gdk.Event) -> bool:
        if self.proc is not None:
            self._stop_recording()
        return False

    def _info(self, text: str, msg_type: Gtk.MessageType = Gtk.MessageType.INFO) -> None:
        dlg = Gtk.MessageDialog(
            transient_for=self, flags=0, message_type=msg_type,
            buttons=Gtk.ButtonsType.OK, text=text,
        )
        dlg.run()
        dlg.destroy()


def main() -> None:
    win = DarkosRecorder()
    win.connect("destroy", Gtk.main_quit)
    win.show_all()
    Gtk.main()


if __name__ == "__main__":
    main()
