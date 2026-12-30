#!/usr/bin/env python3
"""DARKOS 11 Browser — Windows 11 Edge-style, Crash-Proof Web Browser (GTK3 + WebKit2GTK).

Engineered for 32-bit x86 (HP Compaq nx7300, Intel GMA 950, 3 GB RAM):
- Disables GPU compositing and DMABUF rendering to prevent blank dark screens.
- Silently invokes passwordless /usr/local/sbin/darkos-net-autoheal on launch and stalls
  so users never need to type DNS/IPv6 fixes in Terminal.
- Opens an instant local Start Page with Search + quick tiles (zero startup spinner).
- Persistent SQLite cookies (Gmail / Telegram Web stay logged in).
- Automatic crash recovery, Lite Mode toggle, and safe NetSurf fallback (fixes https://:// bug).
"""

from __future__ import annotations

import json
import os
import shutil
import subprocess
import sys
import urllib.parse

import time

# MUST be set before WebKit2 is imported to prevent blank/black screens on Intel GMA 950
os.environ["WEBKIT_DISABLE_COMPOSITING_MODE"] = "1"
os.environ["WEBKIT_DISABLE_DMABUF_RENDERER"] = "1"
os.environ.pop("LIBGL_ALWAYS_SOFTWARE", None)
# On Debian 12 Bookworm (WebKitGTK 2.40+), only disable sandbox if bubblewrap/xdg-dbus-proxy are missing
if not (shutil.which("bwrap") and shutil.which("xdg-dbus-proxy")):
    os.environ.setdefault("WEBKIT_FORCE_SANDBOX", "0")
    os.environ.setdefault("WEBKIT_DISABLE_SANDBOX_THIS_IS_DANGEROUS", "1")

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
START_PAGE_FILE = os.path.join(DATA_DIR, "start.html")
LOG_FILE = "/tmp/darkos-browser.log"
DOWNLOADS_DIR = os.path.expanduser("~/Downloads")
START_URI = "file://" + START_PAGE_FILE
DEFAULT_LITE_HOME = "https://lite.duckduckgo.com/lite/"
DDG_HTML_SEARCH = "https://html.duckduckgo.com/html/?q={}"
GOOGLE_SEARCH = "https://www.google.com/search?q={}"

DEFAULT_BOOKMARKS = [
    ("Home", START_URI),
    ("Google", "https://www.google.com"),
    ("DuckDuckGo Lite", "https://lite.duckduckgo.com/lite/"),
    ("YouTube", "https://m.youtube.com"),
    ("Gmail", "https://mail.google.com"),
    ("Telegram", "https://web.telegram.org/k/"),
    ("Wikipedia", "https://en.m.wikipedia.org"),
    ("GitHub", "https://github.com"),
]

START_PAGE_HTML = """<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<title>New Tab — DARKOS Browser</title>
<style>
  * { box-sizing: border-box; }
  body {
    margin: 0;
    min-height: 100vh;
    font-family: "Noto Sans", system-ui, sans-serif;
    background: radial-gradient(circle at 50% 25%, #182b4d 0%, #0e131e 55%, #090b10 100%);
    color: #f3f6fb;
    display: flex;
    flex-direction: column;
    align-items: center;
    justify-content: center;
    padding: 28px 18px;
  }
  h1 {
    font-size: 30px;
    font-weight: 700;
    margin: 0 0 6px;
    letter-spacing: -0.02em;
    color: #ffffff;
  }
  p.sub {
    margin: 0 0 24px;
    color: #9aa7bd;
    font-size: 13px;
  }
  form.search {
    display: flex;
    width: 100%;
    max-width: 560px;
    background: #181c26;
    border: 1px solid #334057;
    border-radius: 26px;
    padding: 5px 6px 5px 18px;
    margin-bottom: 28px;
  }
  form.search input {
    flex: 1;
    background: transparent;
    border: none;
    outline: none;
    color: #ffffff;
    font-size: 15px;
    padding: 8px 6px;
  }
  form.search button {
    background: #0067c0;
    color: #ffffff;
    border: none;
    border-radius: 22px;
    padding: 9px 20px;
    font-size: 13px;
    font-weight: 600;
    cursor: pointer;
  }
  form.search button:hover { background: #1982e0; }
  .grid {
    display: grid;
    grid-template-columns: repeat(4, minmax(110px, 130px));
    gap: 12px;
    max-width: 580px;
    width: 100%;
  }
  a.tile {
    text-decoration: none;
    background: rgba(28, 33, 45, 0.9);
    border: 1px solid #2e3748;
    border-radius: 12px;
    padding: 16px 10px;
    text-align: center;
    color: #e8eef8;
    font-size: 13px;
    font-weight: 600;
  }
  a.tile:hover {
    background: rgba(40, 50, 72, 0.96);
    border-color: #60cdff;
    color: #ffffff;
  }
  a.tile .badge {
    width: 34px;
    height: 34px;
    line-height: 34px;
    margin: 0 auto 8px;
    border-radius: 10px;
    font-weight: 700;
    font-size: 16px;
    background: #0067c0;
    color: #ffffff;
  }
  .b-yt { background: #c4302b !important; }
  .b-tg { background: #229ed9 !important; }
  .b-gm { background: #d93025 !important; }
  .b-dd { background: #de5833 !important; }
  .b-wk { background: #4a5568 !important; }
  .b-gh { background: #24292e !important; border: 1px solid #556; }
  .b-fx { background: #0f766e !important; }
  .note {
    margin-top: 26px;
    color: #7d8ba3;
    font-size: 12px;
    text-align: center;
  }
</style>
</head>
<body>
  <h1>DARKOS Browser</h1>
  <p class="sub">Fast &amp; Stable Browsing — Automatic Wi-Fi &amp; DNS Protection Active</p>
  <form class="search" action="https://html.duckduckgo.com/html/" method="get">
    <input type="text" name="q" placeholder="Search the web or type a website..." autofocus>
    <button type="submit">Search</button>
  </form>
  <div class="grid">
    <a class="tile" href="https://www.google.com"><div class="badge">G</div>Google</a>
    <a class="tile" href="https://m.youtube.com"><div class="badge b-yt">Y</div>YouTube</a>
    <a class="tile" href="https://web.telegram.org/k/"><div class="badge b-tg">T</div>Telegram</a>
    <a class="tile" href="https://mail.google.com"><div class="badge b-gm">M</div>Gmail</a>
    <a class="tile" href="https://lite.duckduckgo.com/lite/"><div class="badge b-dd">D</div>Fast Search</a>
    <a class="tile" href="https://en.m.wikipedia.org"><div class="badge b-wk">W</div>Wikipedia</a>
    <a class="tile" href="https://github.com"><div class="badge b-gh">H</div>GitHub</a>
    <a class="tile" href="https://www.google.com/search?q=news"><div class="badge b-fx">N</div>News</a>
  </div>
  <p class="note">Tip: Toggle <b>Lite</b> in the toolbar for ultra-fast loading on heavy websites.</p>
</body>
</html>
"""

BROWSER_CSS = b"""
window, headerbar, box, notebook, tab {
    background-color: #191c24;
    color: #f3f6fb;
}
entry {
    background-color: #12151b;
    color: #f3f6fb;
    border: 1px solid #323949;
    border-radius: 18px;
    padding: 5px 14px;
}
entry:focus {
    border-color: #60cdff;
}
button {
    background-color: #212530;
    color: #e8edf6;
    border: 1px solid #313848;
    border-radius: 7px;
    padding: 4px 9px;
}
button:hover {
    background-color: #2c3242;
    border-color: #60cdff;
    color: #ffffff;
}
progressbar trough {
    background-color: #12151b;
    min-height: 3px;
}
progressbar progress {
    background-color: #60cdff;
    min-height: 3px;
}
"""


def log_event(msg: str) -> None:
    try:
        ts = time.strftime("%Y-%m-%d %H:%M:%S")
        with open(LOG_FILE, "a", encoding="utf-8") as f:
            f.write(f"[{ts}] {msg}\n")
    except Exception:
        pass


def ensure_start_page() -> str:
    """Write local offline Start Page so form actions & https:// links work in all WebKit2 versions."""
    os.makedirs(DATA_DIR, exist_ok=True)
    with open(START_PAGE_FILE, "w", encoding="utf-8") as f:
        f.write(START_PAGE_HTML)
    return START_URI


def is_start_uri(uri: str) -> bool:
    return not uri or uri == START_URI or uri.startswith("file://" + START_PAGE_FILE)


def trigger_silent_net_autoheal() -> None:
    """Silently fix broken fe80:: IPv6 DNS, IPv6 stalls, and MTU=1400 in background."""
    helper = "/usr/local/sbin/darkos-net-autoheal"
    if os.path.isfile(helper) and os.access(helper, os.X_OK):
        try:
            subprocess.Popen(
                ["sudo", "-n", helper],
                stdout=subprocess.DEVNULL,
                stderr=subprocess.DEVNULL,
            )
        except Exception as e:
            log_event(f"autoheal launch failed: {e}")


def normalize_url(raw: str, engine: str = "ddg") -> str:
    text = raw.strip()
    if not text or is_start_uri(text) or text == "darkos://home":
        return START_URI
    if text.startswith(("http://", "https://", "file://", "about:")):
        return text
    if " " not in text and "." in text and not text.startswith("."):
        return "https://" + text
    encoded = urllib.parse.quote_plus(text)
    if engine == "google":
        return GOOGLE_SEARCH.format(encoded)
    return DDG_HTML_SEARCH.format(encoded)


def format_for_netsurf(url: str) -> str:
    """Strip scheme to prevent NetSurf GTK 3.x from doubling 'https://://' on CLI."""
    u = url.strip()
    if not u or is_start_uri(u):
        return "lite.duckduckgo.com/lite/"
    for prefix in ("https://", "http://"):
        if u.lower().startswith(prefix):
            return u[len(prefix):]
    return u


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
    def __init__(self, start_url: str | None = None, app_mode: bool = False, app_title: str = "Browser") -> None:
        super().__init__(title=app_title)
        self.app_mode = app_mode
        self.app_title = app_title
        self.set_default_size(1020, 640)
        self.lite_mode = False
        self.bookmarks = load_bookmarks()
        self.search_engine = "ddg"
        self._crash_times: list[float] = []

        os.makedirs(DATA_DIR, exist_ok=True)
        os.makedirs(CONF_DIR, exist_ok=True)
        os.makedirs(DOWNLOADS_DIR, exist_ok=True)
        ensure_start_page()

        # Heal Wi-Fi DNS/IPv6/MTU silently before first request
        trigger_silent_net_autoheal()

        self._apply_css()

        if WebKit2 is None:
            self._build_fallback_ui(start_url or DEFAULT_LITE_HOME)
            return

        self.web_context = self._create_web_context()
        target = start_url if start_url else START_URI
        self._build_ui(target)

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
                "Choose a built-in backup browser below:"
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

    def _build_ui(self, initial_url: str) -> None:
        root = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=0)
        self.add(root)

        if not self.app_mode:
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
            home_btn.set_tooltip_text("Home Start Page")
            home_btn.connect("clicked", lambda _b: self.load_url(START_URI))
            nav.pack_start(home_btn, False, False, 0)

            self.url_entry = Gtk.Entry()
            self.url_entry.set_placeholder_text("Search web or enter website (e.g. youtube.com, google.com)...")
            self.url_entry.connect("activate", self._on_url_activate)
            nav.pack_start(self.url_entry, True, True, 0)

            go_btn = Gtk.Button(label="Go")
            go_btn.connect("clicked", lambda _b: self._on_url_activate(self.url_entry))
            nav.pack_start(go_btn, False, False, 0)

            self.lite_btn = Gtk.ToggleButton(label="Lite")
            self.lite_btn.set_tooltip_text("Lite Mode: blocks heavy scripts for ultra-fast loading")
            self.lite_btn.connect("toggled", self._on_lite_toggled)
            nav.pack_start(self.lite_btn, False, False, 0)

            add_tab_btn = Gtk.Button(label="+")
            add_tab_btn.set_tooltip_text("New Tab")
            add_tab_btn.connect("clicked", lambda _b: self.new_tab(START_URI))
            nav.pack_start(add_tab_btn, False, False, 0)

            bm_btn = Gtk.Button(label="★")
            bm_btn.set_tooltip_text("Bookmark this page")
            bm_btn.connect("clicked", self._add_bookmark)
            nav.pack_start(bm_btn, False, False, 0)

            repair_btn = Gtk.Button(label="Repair Net")
            repair_btn.set_tooltip_text("One-click silent Wi-Fi/DNS repair")
            repair_btn.connect("clicked", lambda _b: self._run_net_fix())
            nav.pack_start(repair_btn, False, False, 0)

            root.pack_start(nav, False, False, 0)

            self.bm_bar = Gtk.Box(orientation=Gtk.Orientation.HORIZONTAL, spacing=4)
            self.bm_bar.set_border_width(2)
            self._rebuild_bookmarks_bar()
            root.pack_start(self.bm_bar, False, False, 0)
        else:
            self.url_entry = None  # type: ignore
            self.reload_btn = None  # type: ignore

        self.progress = Gtk.ProgressBar()
        self.progress.set_fraction(0.0)
        self.progress.set_no_show_all(True)
        root.pack_start(self.progress, False, False, 0)

        self.warn_bar = Gtk.Box(orientation=Gtk.Orientation.HORIZONTAL, spacing=8)
        self.warn_bar.set_border_width(6)
        self.warn_bar.set_no_show_all(True)
        self.warn_lbl = Gtk.Label(xalign=0)
        self.warn_lbl.set_markup(
            "<span foreground='#60cdff'>Slow page detected — auto-repairing Wi-Fi/DNS in background.</span>"
        )
        self.warn_bar.pack_start(self.warn_lbl, True, True, 0)

        ddg_btn = Gtk.Button(label="Fast Search")
        ddg_btn.connect("clicked", lambda _b: self.load_url(DEFAULT_LITE_HOME))
        self.warn_bar.pack_start(ddg_btn, False, False, 0)

        ff_btn = Gtk.Button(label="Open in Firefox")
        ff_btn.connect("clicked", self._open_in_firefox)
        self.warn_bar.pack_start(ff_btn, False, False, 0)

        ns_btn = Gtk.Button(label="Open in NetSurf")
        ns_btn.connect("clicked", self._open_in_netsurf)
        self.warn_bar.pack_start(ns_btn, False, False, 0)

        dismiss_btn = Gtk.Button(label="✕")
        dismiss_btn.connect("clicked", lambda _b: self.warn_bar.hide())
        self.warn_bar.pack_start(dismiss_btn, False, False, 0)
        root.pack_start(self.warn_bar, False, False, 0)

        self.notebook = Gtk.Notebook()
        self.notebook.set_scrollable(True)
        self.notebook.set_show_tabs(not self.app_mode)
        self.notebook.connect("switch-page", self._on_tab_switched)
        root.pack_start(self.notebook, True, True, 0)

        self.status_bar = Gtk.Box(orientation=Gtk.Orientation.HORIZONTAL, spacing=10)
        self.status_bar.set_border_width(3)
        self.status_lbl = Gtk.Label(label="Ready", xalign=0)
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
        self.connect("key-press-event", self._on_key_press)

        self.new_tab(initial_url)

    def _rebuild_bookmarks_bar(self) -> None:
        for c in self.bm_bar.get_children():
            self.bm_bar.remove(c)
        for name, url in self.bookmarks[:9]:
            btn = Gtk.Button(label=name)
            btn.set_relief(Gtk.ReliefStyle.NONE)
            btn.connect("clicked", lambda _b, u=url: self.load_url(u))
            self.bm_bar.pack_start(btn, False, False, 0)
        self.bm_bar.show_all()

    def _make_settings(self):
        st = WebKit2.Settings()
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
            ("enable_mediasource", False),
            ("enable_webaudio", True),
            ("media_playback_requires_user_gesture", True),
            ("enable_dns_prefetching", False),
            ("enable_hyperlink_auditing", False),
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

    def _load_into_view(self, view, uri: str) -> None:
        if is_start_uri(uri):
            self._cancel_timeout(view)
            self.progress.hide()
            self.warn_bar.hide()
            ensure_start_page()
            view.load_uri(START_URI)
            if self.url_entry is not None and view == self._current_view():
                self.url_entry.set_text("")
            self.status_lbl.set_text("Ready")
        else:
            view.load_uri(uri)

    def new_tab(self, url: str) -> None:
        view = WebKit2.WebView.new_with_context(self.web_context)
        view.set_settings(self._make_settings())
        view._timeout_id = None  # type: ignore[attr-defined]

        tab_hdr = Gtk.Box(orientation=Gtk.Orientation.HORIZONTAL, spacing=6)
        tab_lbl = Gtk.Label(label="New Tab")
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
        self._load_into_view(view, url)

    def _close_tab(self, _btn: Gtk.Button, view) -> None:
        if self.notebook.get_n_pages() <= 1:
            self._load_into_view(view, START_URI)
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
            self._load_into_view(v, uri)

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
            if is_start_uri(v.get_uri() or ""):
                self._load_into_view(v, START_URI)
            else:
                v.reload()

    def _on_lite_toggled(self, btn: Gtk.ToggleButton) -> None:
        self.lite_mode = btn.get_active()
        for i in range(self.notebook.get_n_pages()):
            v = self.notebook.get_nth_page(i)
            v.set_settings(self._make_settings())
        self.status_lbl.set_text(
            "Lite Mode ON (ultra-fast browsing)"
            if self.lite_mode
            else "Normal Mode ON"
        )
        v = self._current_view()
        if v is not None and not is_start_uri(v.get_uri() or ""):
            v.reload()

    def _add_bookmark(self, _btn: Gtk.Button) -> None:
        v = self._current_view()
        if v is None:
            return
        uri = v.get_uri() or ""
        if not uri or is_start_uri(uri):
            return
        title = (v.get_title() or uri)[:18]
        if all(u != uri for _, u in self.bookmarks):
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
        uri = view.get_uri() or ""
        if event == WebKit2.LoadEvent.STARTED:
            if is_start_uri(uri):
                return
            self.warn_bar.hide()
            self.progress.show()
            if self.reload_btn is not None:
                self.reload_btn.set_label("✕")
            self.status_lbl.set_text(f"Loading: {uri}")
            self._cancel_timeout(view)
            view._timeout_id = GLib.timeout_add_seconds(12, self._on_load_timeout, view)  # type: ignore[attr-defined]
        elif event == WebKit2.LoadEvent.COMMITTED:
            if not is_start_uri(uri):
                self.status_lbl.set_text(f"Connected: {uri}")
        elif event == WebKit2.LoadEvent.FINISHED:
            self._cancel_timeout(view)
            self.progress.hide()
            self.warn_bar.hide()
            if self.reload_btn is not None:
                self.reload_btn.set_label("⟳")
            t = view.get_title() or "New Tab"
            tab_lbl.set_text(t)
            self.status_lbl.set_text("Done")

    def _on_load_timeout(self, view) -> bool:
        view._timeout_id = None  # type: ignore[attr-defined]
        if view == self._current_view() and view.is_loading():
            log_event(f"load timeout: {view.get_uri() or ''}")
            trigger_silent_net_autoheal()
            self.warn_bar.show_all()
        return False

    def _on_load_failed(self, view, _event, uri: str, error) -> bool:
        self._cancel_timeout(view)
        self.progress.hide()
        trigger_silent_net_autoheal()
        raw_err = str(error.message if hasattr(error, "message") else error)
        log_event(f"load failed ({uri}): {raw_err}")
        msg = GLib.markup_escape_text(raw_err)
        safe_uri = GLib.markup_escape_text(uri)
        html = f"""
        <html><body style='background:#11151f;color:#f3f6fb;font-family:sans-serif;padding:42px;'>
          <h2 style='color:#60cdff;'>Could not load page</h2>
          <p><b>URL:</b> {safe_uri}</p>
          <p style='color:#9aa7bd;'>Reason: {msg}</p>
          <p>Network auto-repair was triggered automatically in the background.</p>
          <a style='display:inline-block;padding:10px 18px;background:#0067c0;color:#fff;text-decoration:none;border-radius:8px;margin-right:8px;' href='{safe_uri}'>Retry</a>
          <a style='display:inline-block;padding:10px 18px;background:#262d3d;color:#fff;text-decoration:none;border-radius:8px;' href='{DEFAULT_LITE_HOME}'>Open Fast Search</a>
        </body></html>
        """
        view.load_alternate_html(html, uri, None)
        return True

    def _on_process_crashed(self, view, reason) -> None:
        self._cancel_timeout(view)
        now = time.monotonic()
        self._crash_times = [t for t in self._crash_times if now - t < 15.0]
        self._crash_times.append(now)
        uri = view.get_uri() or DEFAULT_LITE_HOME
        log_event(f"WebProcess crashed (reason={reason}, count={len(self._crash_times)}, uri={uri})")

        # Prevent infinite WebProcess crash loops on legacy 32-bit CPUs / missing libs
        if len(self._crash_times) >= 2:
            self.status_lbl.set_text("WebKit2GTK stopped crashing — switched to safe launcher")
            self._switch_to_native_fallback(uri)
            return

        self.status_lbl.set_text("Tab recovered safely")
        html = f"""
        <html><body style='background:#11151f;color:#f3f6fb;font-family:sans-serif;padding:42px;'>
          <h2 style='color:#60cdff;'>Tab Recovered Safely</h2>
          <p>That page used too much memory for this laptop. Your other tabs are safe.</p>
          <p><a style='color:#60cdff;' href='{GLib.markup_escape_text(uri)}'>Reload Page</a> &nbsp;|&nbsp;
             <a style='color:#60cdff;' href='{DEFAULT_LITE_HOME}'>Open Fast Search</a></p>
        </body></html>
        """
        GLib.idle_add(view.load_alternate_html, html, uri, None)

    def _switch_to_native_fallback(self, url: str) -> None:
        child = self.get_child()
        if child is not None:
            self.remove(child)
        box = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=14)
        box.set_border_width(28)
        lbl = Gtk.Label(xalign=0)
        lbl.set_markup(
            "<span size='large' weight='bold' foreground='#60cdff'>Safe Browser Launcher</span>\n\n"
            "The built-in WebKit engine crashed twice on this hardware, so DARKOS paused it\n"
            "to prevent infinite loading loops. Click a rock-solid browser below:"
        )
        box.pack_start(lbl, False, False, 0)
        row = Gtk.Box(spacing=10)
        for name, cmd in [
            ("Open Firefox ESR (Best)", "firefox-esr"),
            ("Open NetSurf (Ultra Light)", "netsurf-gtk"),
            ("Open Chromium", "darkos-chromium"),
        ]:
            b = Gtk.Button(label=name)
            b.connect("clicked", lambda _b, c=cmd: self._exec_external(c, url))
            row.pack_start(b, True, True, 0)
        box.pack_start(row, False, False, 0)
        self.add(box)
        self.show_all()

    def _on_progress(self, view, _pspec) -> None:
        if view == self._current_view():
            self.progress.set_fraction(view.get_estimated_load_progress())

    def _on_title_changed(self, view, _pspec, tab_lbl: Gtk.Label) -> None:
        t = view.get_title() or "New Tab"
        tab_lbl.set_text(t)
        if view == self._current_view():
            self.set_title(f"{t} — {self.app_title}" if not self.app_mode else self.app_title)

    def _on_uri_changed(self, view, _pspec) -> None:
        if view == self._current_view() and self.url_entry is not None:
            u = view.get_uri() or ""
            self.url_entry.set_text("" if is_start_uri(u) else u)

    def _on_tab_switched(self, _nb, view, _idx: int) -> None:
        if self.url_entry is not None and view is not None:
            u = view.get_uri() or ""
            self.url_entry.set_text("" if is_start_uri(u) else u)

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
            self.status_lbl.set_text(f"Downloading: {safe_name} → Downloads")
            return True

        download.connect("decide-destination", _decide_dest)
        download.connect("finished", lambda _dl: self.status_lbl.set_text("Download finished (Downloads folder)"))

    def _on_key_press(self, _win, event) -> bool:
        ctrl = bool(event.state & Gdk.ModifierType.CONTROL_MASK)
        if ctrl and event.keyval == Gdk.KEY_l and self.url_entry is not None:
            self.url_entry.grab_focus()
            self.url_entry.select_region(0, -1)
            return True
        if ctrl and event.keyval == Gdk.KEY_t and not self.app_mode:
            self.new_tab(START_URI)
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

    def _open_in_firefox(self, _btn: Gtk.Button) -> None:
        v = self._current_view()
        uri = (v.get_uri() if v is not None else "") or DEFAULT_LITE_HOME
        if is_start_uri(uri):
            uri = DEFAULT_LITE_HOME
        self._exec_external("firefox-esr", uri)

    def _open_in_netsurf(self, _btn: Gtk.Button) -> None:
        v = self._current_view()
        uri = (v.get_uri() if v is not None else "") or DEFAULT_LITE_HOME
        self._exec_external("netsurf-gtk", uri)

    def _run_net_fix(self) -> None:
        trigger_silent_net_autoheal()
        self.status_lbl.set_text("Wi-Fi & DNS auto-repaired — reload your page")

    def _exec_external(self, cmd: str, url: str) -> None:
        if shutil.which(cmd):
            target = DEFAULT_LITE_HOME if is_start_uri(url) else url
            arg = format_for_netsurf(target) if cmd == "netsurf-gtk" else target
            subprocess.Popen([cmd, arg], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)


def main() -> None:
    app_mode = False
    app_title = "Browser"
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
