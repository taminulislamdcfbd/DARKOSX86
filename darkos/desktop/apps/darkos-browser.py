#!/usr/bin/env python3
"""DARKOS Browser — Ultra-Light, Crash-Resistant Web Browser (GTK3 + WebKit2GTK).

Designed specifically for 32-bit x86 (HP Compaq nx7300, Intel GMA 950, 3 GB RAM).
Automatically disables GPU compositing and DMABUF rendering to eliminate blank
dark screens, crashes, and X11 compositor deadlocks. Includes persistent cookies
(Gmail / Telegram Web login stays signed in), tabbed browsing, smart search bar,
bookmarks, download manager, Lite Mode toggle, timeout warnings, and crash recovery.
"""

from __future__ import annotations

import json
import os
import shutil
import subprocess
import sys
import urllib.parse

# MUST be set before WebKit2 is imported to prevent blank/black screens on Intel GMA 950
os.environ["WEBKIT_DISABLE_COMPOSITING_MODE"] = "1"
os.environ["WEBKIT_DISABLE_DMABUF_RENDERER"] = "1"
os.environ.setdefault("WEBKIT_FORCE_SANDBOX", "0")
os.environ.pop("LIBGL_ALWAYS_SOFTWARE", None)

import gi
gi.require_version("Gtk", "3.0")
WEBKIT_VER = None
for _ver in ("4.1", "4.0"):
    try:
        gi.require_version("WebKit2", _ver)
        WEBKIT_VER = _ver
        break
    except ValueError:
        continue

from gi.repository import Gdk, GLib, Gtk

if WEBKIT_VER is not None:
    from gi.repository import WebKit2  # type: ignore
else:
    WebKit2 = None  # type: ignore

DATA_DIR = os.path.expanduser("~/.local/share/darkos-browser")
CONF_DIR = os.path.expanduser("~/.config/darkos-browser")
BOOKMARKS_FILE = os.path.join(CONF_DIR, "bookmarks.json")
DOWNLOADS_DIR = os.path.expanduser("~/Downloads")
DEFAULT_HOME = "https://duckduckgo.com/lite/"
DEFAULT_SEARCH = "https://html.duckduckgo.com/html/?q={}"
GOOGLE_SEARCH = "https://www.google.com/search?q={}"

DEFAULT_BOOKMARKS = [
    ("Google", "https://www.google.com"),
    ("DuckDuckGo Lite", "https://lite.duckduckgo.com/lite/"),
    ("YouTube Mobile", "https://m.youtube.com"),
    ("Gmail", "https://mail.google.com"),
    ("Telegram Web", "https://web.telegram.org/k/"),
    ("Wikipedia", "https://en.m.wikipedia.org"),
    ("GitHub", "https://github.com"),
]

BROWSER_CSS = b"""
window, headerbar, box, notebook, tab {
    background-color: #0b0b0f;
    color: #f3f1ec;
}
entry {
    background-color: #15151d;
    color: #f3f1ec;
    border: 1px solid #30303e;
    border-radius: 6px;
    padding: 4px 10px;
}
entry:focus {
    border-color: #d4a43a;
}
button {
    background-color: #16161f;
    color: #f3f1ec;
    border: 1px solid #2b2b38;
    border-radius: 5px;
    padding: 3px 8px;
}
button:hover {
    border-color: #d4a43a;
    color: #d4a43a;
}
progressbar trough {
    background-color: #121218;
    min-height: 3px;
}
progressbar progress {
    background-color: #d4a43a;
    min-height: 3px;
}
"""


def normalize_url(raw: str, engine: str = "google") -> str:
    text = raw.strip()
    if not text:
        return DEFAULT_HOME
    if text.startswith(("http://", "https://", "file://", "about:")):
        return text
    if " " not in text and "." in text and not text.startswith("."):
        return "https://" + text
    encoded = urllib.parse.quote_plus(text)
    if engine == "ddg":
        return DEFAULT_SEARCH.format(encoded)
    return GOOGLE_SEARCH.format(encoded)


def load_bookmarks() -> list[tuple[str, str]]:
    try:
        if os.path.isfile(BOOKMARKS_FILE):
            with open(BOOKMARKS_FILE, "r", encoding="utf-8") as f:
                data = json.load(f)
            if isinstance(data, list) and data:
                return [(str(a), str(b)) for a, b in data]
    except Exception:
        pass
    return list(DEFAULT_BOOKMARKS)


def save_bookmarks(bms: list[tuple[str, str]]) -> None:
    try:
        os.makedirs(CONF_DIR, exist_ok=True)
        with open(BOOKMARKS_FILE, "w", encoding="utf-8") as f:
            json.dump(bms, f, indent=2, ensure_ascii=False)
    except Exception:
        pass


class DarkosBrowser(Gtk.Window):
    def __init__(self, start_url: str | None = None, app_mode: bool = False, app_title: str = "DARKOS Browser") -> None:
        super().__init__(title=app_title)
        self.app_mode = app_mode
        self.app_title = app_title
        self.set_default_size(980, 620)
        self.lite_mode = False
        self.bookmarks = load_bookmarks()
        self.search_engine = "google"

        os.makedirs(DATA_DIR, exist_ok=True)
        os.makedirs(CONF_DIR, exist_ok=True)
        os.makedirs(DOWNLOADS_DIR, exist_ok=True)

        self._apply_css()

        if WebKit2 is None:
            self._build_fallback_ui(start_url or DEFAULT_HOME)
            return

        self.web_context = self._create_web_context()
        self._build_ui(start_url or ("https://www.google.com" if not app_mode else start_url))

    def _apply_css(self) -> None:
        provider = Gtk.CssProvider()
        provider.load_from_data(BROWSER_CSS)
        screen = Gdk.Screen.get_default()
        if screen is not None:
            Gtk.StyleContext.add_provider_for_screen(
                screen, provider, Gtk.STYLE_PROVIDER_PRIORITY_APPLICATION
            )

    def _create_web_context(self):
        ctx = WebKit2.WebContext.get_default()
        try:
            ctx.set_cache_model(WebKit2.CacheModel.WEB_BROWSER)
        except Exception:
            pass
        try:
            cm = ctx.get_cookie_manager()
            cookie_path = os.path.join(DATA_DIR, "cookies.sqlite")
            cm.set_persistent_storage(cookie_path, WebKit2.CookiePersistentStorage.SQLITE)
            cm.set_accept_policy(WebKit2.CookieAcceptPolicy.ALWAYS)
        except Exception:
            pass
        try:
            ctx.connect("download-started", self._on_download_started)
        except Exception:
            pass
        try:
            ctx.set_preferred_languages(["en-US", "bn-BD", "en"])
        except Exception:
            pass
        return ctx

    def _build_fallback_ui(self, url: str) -> None:
        box = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=12)
        box.set_border_width(24)
        lbl = Gtk.Label(
            label=(
                "WebKit2GTK engine is not installed yet.\n"
                "Launching lightweight fallback browser (NetSurf / Firefox / Chromium)..."
            )
        )
        box.pack_start(lbl, False, False, 0)
        row = Gtk.Box(spacing=10)
        for name, cmd in [("NetSurf (Ultra Light)", "netsurf-gtk"), ("Firefox ESR", "firefox-esr"), ("Chromium", "darkos-chromium")]:
            b = Gtk.Button(label=name)
            b.connect("clicked", lambda _b, c=cmd: self._exec_external(c, url))
            row.pack_start(b, True, True, 0)
        box.pack_start(row, False, False, 0)
        self.add(box)

    def _build_ui(self, initial_url: str | None) -> None:
        root = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=0)
        self.add(root)

        if not self.app_mode:
            # Top navigation toolbar
            nav = Gtk.Box(orientation=Gtk.Orientation.HORIZONTAL, spacing=5)
            nav.set_border_width(6)

            self.back_btn = Gtk.Button(label="◀")
            self.back_btn.set_tooltip_text("Back")
            self.back_btn.connect("clicked", lambda _b: self._with_view(lambda v: v.go_back()))
            nav.pack_start(self.back_btn, False, False, 0)

            self.fwd_btn = Gtk.Button(label="▶")
            self.fwd_btn.set_tooltip_text("Forward")
            self.fwd_btn.connect("clicked", lambda _b: self._with_view(lambda v: v.go_forward()))
            nav.pack_start(self.fwd_btn, False, False, 0)

            self.reload_btn = Gtk.Button(label="⟳")
            self.reload_btn.set_tooltip_text("Reload / Stop")
            self.reload_btn.connect("clicked", self._on_reload_or_stop)
            nav.pack_start(self.reload_btn, False, False, 0)

            home_btn = Gtk.Button(label="⌂")
            home_btn.set_tooltip_text("Home (Fast Start)")
            home_btn.connect("clicked", lambda _b: self.load_url("https://www.google.com"))
            nav.pack_start(home_btn, False, False, 0)

            self.url_entry = Gtk.Entry()
            self.url_entry.set_placeholder_text("Search Google or enter website (e.g. youtube.com, gmail.com)...")
            self.url_entry.connect("activate", self._on_url_activate)
            nav.pack_start(self.url_entry, True, True, 0)

            go_btn = Gtk.Button(label="Go")
            go_btn.connect("clicked", lambda _b: self._on_url_activate(self.url_entry))
            nav.pack_start(go_btn, False, False, 0)

            self.lite_btn = Gtk.ToggleButton(label="Lite")
            self.lite_btn.set_tooltip_text("Lite Mode: blocks heavy scripts/media for ultra-fast loading")
            self.lite_btn.connect("toggled", self._on_lite_toggled)
            nav.pack_start(self.lite_btn, False, False, 0)

            add_tab_btn = Gtk.Button(label="+")
            add_tab_btn.set_tooltip_text("New Tab")
            add_tab_btn.connect("clicked", lambda _b: self.new_tab("https://www.google.com"))
            nav.pack_start(add_tab_btn, False, False, 0)

            bm_btn = Gtk.Button(label="★")
            bm_btn.set_tooltip_text("Bookmark this page")
            bm_btn.connect("clicked", self._add_bookmark)
            nav.pack_start(bm_btn, False, False, 0)

            fix_btn = Gtk.Button(label="Fix Net")
            fix_btn.set_tooltip_text("Diagnose & fix slow Wi-Fi / DNS / MTU")
            fix_btn.connect("clicked", lambda _b: self._run_net_fix())
            nav.pack_start(fix_btn, False, False, 0)

            root.pack_start(nav, False, False, 0)

            # Bookmarks bar
            self.bm_bar = Gtk.Box(orientation=Gtk.Orientation.HORIZONTAL, spacing=4)
            self.bm_bar.set_border_width(2)
            self._rebuild_bookmarks_bar()
            root.pack_start(self.bm_bar, False, False, 0)
        else:
            self.url_entry = None  # type: ignore
            self.reload_btn = None  # type: ignore

        # Slim loading progress bar
        self.progress = Gtk.ProgressBar()
        self.progress.set_fraction(0.0)
        self.progress.set_no_show_all(True)
        root.pack_start(self.progress, False, False, 0)

        # Timeout warning banner (hidden unless a page stalls > 15s)
        self.warn_bar = Gtk.Box(orientation=Gtk.Orientation.HORIZONTAL, spacing=8)
        self.warn_bar.set_border_width(6)
        self.warn_bar.set_no_show_all(True)
        self.warn_lbl = Gtk.Label(xalign=0)
        self.warn_lbl.set_markup(
            "<span foreground='#d4a43a'>Page is taking a long time to respond.</span>"
        )
        self.warn_bar.pack_start(self.warn_lbl, True, True, 0)

        ddg_btn = Gtk.Button(label="Try Lite Search")
        ddg_btn.connect("clicked", lambda _b: self.load_url(DEFAULT_HOME))
        self.warn_bar.pack_start(ddg_btn, False, False, 0)

        ns_btn = Gtk.Button(label="Open in NetSurf")
        ns_btn.connect("clicked", self._open_in_netsurf)
        self.warn_bar.pack_start(ns_btn, False, False, 0)

        fix2_btn = Gtk.Button(label="Fix Wi-Fi/DNS")
        fix2_btn.connect("clicked", lambda _b: self._run_net_fix())
        self.warn_bar.pack_start(fix2_btn, False, False, 0)

        dismiss_btn = Gtk.Button(label="✕")
        dismiss_btn.connect("clicked", lambda _b: self.warn_bar.hide())
        self.warn_bar.pack_start(dismiss_btn, False, False, 0)
        root.pack_start(self.warn_bar, False, False, 0)

        # Tabs container
        self.notebook = Gtk.Notebook()
        self.notebook.set_scrollable(True)
        self.notebook.set_show_tabs(not self.app_mode)
        self.notebook.connect("switch-page", self._on_tab_switched)
        root.pack_start(self.notebook, True, True, 0)

        # Status bar
        self.status_bar = Gtk.Box(orientation=Gtk.Orientation.HORIZONTAL, spacing=10)
        self.status_bar.set_border_width(3)
        self.status_lbl = Gtk.Label(label="Ready — DARKOS Browser (WebKit2GTK Safe Mode)", xalign=0)
        self.status_lbl.set_ellipsize(3)
        self.status_bar.pack_start(self.status_lbl, True, True, 0)

        if not self.app_mode:
            zm_out = Gtk.Button(label="−")
            zm_out.connect("clicked", lambda _b: self._zoom(-0.1))
            self.status_bar.pack_start(zm_out, False, False, 0)
            zm_in = Gtk.Button(label="+")
            zm_in.connect("clicked", lambda _b: self._zoom(0.1))
            self.status_bar.pack_start(zm_in, False, False, 0)

        root.pack_start(self.status_bar, False, False, 0)

        # Keyboard shortcuts
        self.connect("key-press-event", self._on_key_press)

        self.new_tab(initial_url or "https://www.google.com")

    def _rebuild_bookmarks_bar(self) -> None:
        for c in self.bm_bar.get_children():
            self.bm_bar.remove(c)
        for name, url in self.bookmarks[:8]:
            btn = Gtk.Button(label=name)
            btn.set_relief(Gtk.ReliefStyle.NONE)
            btn.connect("clicked", lambda _b, u=url: self.load_url(u))
            self.bm_bar.pack_start(btn, False, False, 0)
        self.bm_bar.show_all()

    def _make_settings(self):
        st = WebKit2.Settings()
        # Crash-proof & fast settings for HP Compaq nx7300 (GMA 950, 3 GB RAM)
        for attr, val in (
            ("enable_webgl", False),
            ("enable_accelerated_2d_canvas", False),
            ("enable_smooth_scrolling", False),
            ("enable_page_cache", True),
            ("enable_offline_web_application_cache", False),
            ("enable_developer_extras", False),
            ("enable_javascript", not self.lite_mode),
            ("auto_load_images", True),
            ("enable_media_stream", False),
            ("enable_mediasource", True),
            ("enable_webaudio", True),
            ("media_playback_requires_user_gesture", True),
            ("enable_dns_prefetching", False),
            ("enable_hyperlink_auditing", False),
            ("user_agent", "Mozilla/5.0 (X11; Linux i686) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36"),
        ):
            try:
                setattr(st.props, attr, val)
            except Exception:
                pass
        try:
            st.set_hardware_acceleration_policy(WebKit2.HardwareAccelerationPolicy.NEVER)
        except Exception:
            pass
        return st

    def new_tab(self, url: str) -> None:
        view = WebKit2.WebView.new_with_context(self.web_context)
        view.set_settings(self._make_settings())
        view._timeout_id = None  # type: ignore[attr-defined]

        # Tab header with close button
        tab_hdr = Gtk.Box(orientation=Gtk.Orientation.HORIZONTAL, spacing=6)
        tab_lbl = Gtk.Label(label="Loading...")
        tab_lbl.set_max_width_chars(20)
        tab_lbl.set_ellipsize(3)
        tab_hdr.pack_start(tab_lbl, False, False, 0)
        if not self.app_mode:
            close_btn = Gtk.Button(label="×")
            close_btn.set_relief(Gtk.ReliefStyle.NONE)
            close_btn.connect("clicked", self._close_tab, view)
            tab_hdr.pack_start(close_btn, False, False, 0)
        tab_hdr.show_all()

        view.connect("load-changed", self._on_load_changed, tab_lbl)
        view.connect("load-failed", self._on_load_failed)
        view.connect("notify::estimated-load-progress", self._on_progress)
        view.connect("notify::title", self._on_title_changed, tab_lbl)
        view.connect("notify::uri", self._on_uri_changed)
        view.connect("web-process-terminated", self._on_process_crashed)
        view.connect("create", self._on_popup_request)

        idx = self.notebook.append_page(view, tab_hdr)
        view.show()
        self.notebook.set_current_page(idx)
        view.load_uri(url)

    def _close_tab(self, _btn: Gtk.Button, view) -> None:
        if self.notebook.get_n_pages() <= 1:
            view.load_uri("https://www.google.com")
            return
        idx = self.notebook.page_num(view)
        if idx >= 0:
            self._cancel_timeout(view)
            self.notebook.remove_page(idx)

    def _current_view(self):
        idx = self.notebook.get_current_page()
        if idx < 0:
            return None
        return self.notebook.get_nth_page(idx)

    def _with_view(self, fn) -> None:
        v = self._current_view()
        if v is not None:
            fn(v)

    def load_url(self, raw: str) -> None:
        uri = normalize_url(raw, self.search_engine)
        v = self._current_view()
        if v is not None:
            self.warn_bar.hide()
            v.load_uri(uri)

    def _on_url_activate(self, entry: Gtk.Entry) -> None:
        self.load_url(entry.get_text())

    def _on_reload_or_stop(self, _btn: Gtk.Button) -> None:
        v = self._current_view()
        if v is None:
            return
        if v.is_loading():
            v.stop_loading()
        else:
            self.warn_bar.hide()
            v.reload()

    def _on_lite_toggled(self, btn: Gtk.ToggleButton) -> None:
        self.lite_mode = btn.get_active()
        for i in range(self.notebook.get_n_pages()):
            v = self.notebook.get_nth_page(i)
            v.set_settings(self._make_settings())
        self.status_lbl.set_text(
            "Lite Mode ON (JavaScript disabled for ultra-fast loading)"
            if self.lite_mode
            else "Normal Mode ON (JavaScript enabled)"
        )
        self._with_view(lambda v: v.reload())

    def _add_bookmark(self, _btn: Gtk.Button) -> None:
        v = self._current_view()
        if v is None:
            return
        uri = v.get_uri() or ""
        title = (v.get_title() or uri)[:18]
        if uri and all(u != uri for _, u in self.bookmarks):
            self.bookmarks.append((title, uri))
            save_bookmarks(self.bookmarks)
            self._rebuild_bookmarks_bar()
            self.status_lbl.set_text(f"Bookmarked: {title}")

    def _zoom(self, delta: float) -> None:
        v = self._current_view()
        if v is not None:
            z = max(0.5, min(2.5, v.get_zoom_level() + delta))
            v.set_zoom_level(z)
            self.status_lbl.set_text(f"Zoom: {int(z * 100)}%")

    def _cancel_timeout(self, view) -> None:
        tid = getattr(view, "_timeout_id", None)
        if tid is not None:
            try:
                GLib.source_remove(tid)
            except Exception:
                pass
            view._timeout_id = None  # type: ignore[attr-defined]

    def _on_load_changed(self, view, event, tab_lbl: Gtk.Label) -> None:
        if event == WebKit2.LoadEvent.STARTED:
            self.warn_bar.hide()
            self.progress.show()
            if self.reload_btn is not None:
                self.reload_btn.set_label("✕")
            self.status_lbl.set_text(f"Loading: {view.get_uri() or ''}")
            self._cancel_timeout(view)
            view._timeout_id = GLib.timeout_add_seconds(15, self._on_load_timeout, view)  # type: ignore[attr-defined]
        elif event == WebKit2.LoadEvent.COMMITTED:
            self.status_lbl.set_text(f"Connected: {view.get_uri() or ''}")
        elif event == WebKit2.LoadEvent.FINISHED:
            self._cancel_timeout(view)
            self.progress.hide()
            self.warn_bar.hide()
            if self.reload_btn is not None:
                self.reload_btn.set_label("⟳")
            t = view.get_title() or view.get_uri() or "Done"
            tab_lbl.set_text(t)
            self.status_lbl.set_text("Done")

    def _on_load_timeout(self, view) -> bool:
        view._timeout_id = None  # type: ignore[attr-defined]
        if view == self._current_view() and view.is_loading():
            self.warn_lbl.set_markup(
                "<span foreground='#d4a43a'>Slow connection or heavy page detected. Try Lite Search, NetSurf, or Fix Wi-Fi/DNS.</span>"
            )
            self.warn_bar.show_all()
        return False

    def _on_load_failed(self, view, _event, uri: str, error) -> bool:
        self._cancel_timeout(view)
        self.progress.hide()
        msg = GLib.markup_escape_text(str(error.message if hasattr(error, "message") else error))
        safe_uri = GLib.markup_escape_text(uri)
        html = f"""
        <html><body style='background:#0a0a0d;color:#f3f1ec;font-family:sans-serif;padding:40px;'>
          <h2 style='color:#d4a43a;'>Could not load page</h2>
          <p><b>URL:</b> {safe_uri}</p>
          <p style='color:#a8a29e;'>Reason: {msg}</p>
          <p>Tips for fast browsing on DARKOS X86:</p>
          <ul>
            <li>Check Wi-Fi connection at bottom-right panel.</li>
            <li>Click <b>Fix Net</b> on the toolbar to reset IPv6/DNS/MTU.</li>
            <li>Try <a style='color:#d4a43a;' href='https://lite.duckduckgo.com/lite/'>DuckDuckGo Lite</a> for instant search.</li>
          </ul>
          <a style='display:inline-block;padding:10px 18px;background:#c43030;color:#fff;text-decoration:none;border-radius:6px;' href='{safe_uri}'>Retry</a>
        </body></html>
        """
        view.load_alternate_html(html, uri, None)
        return True

    def _on_process_crashed(self, view, reason) -> None:
        self._cancel_timeout(view)
        uri = view.get_uri() or DEFAULT_HOME
        self.status_lbl.set_text("Tab recovered from renderer crash — reloading safely...")
        html = f"""
        <html><body style='background:#0a0a0d;color:#f3f1ec;font-family:sans-serif;padding:40px;'>
          <h2 style='color:#c43030;'>Tab Recovered Safely</h2>
          <p>The page used too much memory or crashed the renderer on this 32-bit laptop.</p>
          <p><a style='color:#d4a43a;' href='{GLib.markup_escape_text(uri)}'>Reload Page</a> &nbsp;|&nbsp;
             <a style='color:#d4a43a;' href='https://lite.duckduckgo.com/lite/'>Open Lite Search</a></p>
        </body></html>
        """
        GLib.idle_add(view.load_alternate_html, html, uri, None)

    def _on_progress(self, view, _pspec) -> None:
        if view == self._current_view():
            frac = view.get_estimated_load_progress()
            self.progress.set_fraction(frac)

    def _on_title_changed(self, view, _pspec, tab_lbl: Gtk.Label) -> None:
        t = view.get_title() or "New Tab"
        tab_lbl.set_text(t)
        if view == self._current_view():
            self.set_title(f"{t} — {self.app_title}" if not self.app_mode else self.app_title)

    def _on_uri_changed(self, view, _pspec) -> None:
        if view == self._current_view() and self.url_entry is not None:
            self.url_entry.set_text(view.get_uri() or "")

    def _on_tab_switched(self, _nb, view, _idx: int) -> None:
        if self.url_entry is not None and view is not None:
            self.url_entry.set_text(view.get_uri() or "")

    def _on_popup_request(self, _view, nav_action):
        try:
            uri = nav_action.get_request().get_uri()
            if uri:
                self.new_tab(uri)
        except Exception:
            pass
        return None

    def _on_download_started(self, _ctx, download) -> None:
        def _decide_dest(_dl, suggested: str) -> bool:
            safe_name = os.path.basename(suggested or "download.bin")
            dest = os.path.join(DOWNLOADS_DIR, safe_name)
            download.set_destination(f"file://{dest}")
            self.status_lbl.set_text(f"Downloading: {safe_name} → ~/Downloads/")
            return True

        download.connect("decide-destination", _decide_dest)
        download.connect("finished", lambda _dl: self.status_lbl.set_text("Download finished (~/Downloads/)"))

    def _on_key_press(self, _win, event) -> bool:
        ctrl = bool(event.state & Gdk.ModifierType.CONTROL_MASK)
        if ctrl and event.keyval == Gdk.KEY_l and self.url_entry is not None:
            self.url_entry.grab_focus()
            self.url_entry.select_region(0, -1)
            return True
        if ctrl and event.keyval == Gdk.KEY_t and not self.app_mode:
            self.new_tab("https://www.google.com")
            return True
        if ctrl and event.keyval == Gdk.KEY_r:
            self._with_view(lambda v: v.reload())
            return True
        if ctrl and event.keyval == Gdk.KEY_w and not self.app_mode:
            v = self._current_view()
            if v is not None:
                self._close_tab(Gtk.Button(), v)
            return True
        return False

    def _open_in_netsurf(self, _btn: Gtk.Button) -> None:
        v = self._current_view()
        uri = (v.get_uri() if v is not None else "") or DEFAULT_HOME
        self._exec_external("netsurf-gtk", uri)

    def _run_net_fix(self) -> None:
        if shutil.which("xfce4-terminal") and os.path.isfile("/usr/local/bin/darkos-net-fix"):
            subprocess.Popen(["xfce4-terminal", "--title=DARKOS Fix Wi-Fi/DNS", "-e", "/usr/local/bin/darkos-net-fix"])

    def _exec_external(self, cmd: str, url: str) -> None:
        if shutil.which(cmd):
            subprocess.Popen([cmd, url])


def main() -> None:
    app_mode = False
    app_title = "DARKOS Browser"
    start_url = None
    for arg in sys.argv[1:]:
        if arg.startswith("--app="):
            app_mode = True
            start_url = arg.split("=", 1)[1]
        elif arg.startswith("--title="):
            app_title = arg.split("=", 1)[1]
        elif start_url is None:
            start_url = arg

    win = DarkosBrowser(start_url=start_url, app_mode=app_mode, app_title=app_title)
    win.connect("destroy", Gtk.main_quit)
    win.show_all()
    Gtk.main()


if __name__ == "__main__":
    main()
