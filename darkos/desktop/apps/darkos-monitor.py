#!/usr/bin/env python3
"""DARKOS System Monitor — Real Kernel Telemetry via /proc, /sys & psutil."""

from __future__ import annotations

import glob
import os

import psutil
import gi
gi.require_version("Gtk", "3.0")
from gi.repository import Gtk, GLib


def read_battery() -> str:
    for bat in sorted(glob.glob("/sys/class/power_supply/BAT*")):
        cap_file = os.path.join(bat, "capacity")
        stat_file = os.path.join(bat, "status")
        if os.path.exists(cap_file):
            cap = open(cap_file, encoding="utf-8").read().strip()
            status = open(stat_file, encoding="utf-8").read().strip() if os.path.exists(stat_file) else "Unknown"
            return f"{os.path.basename(bat)}: {cap}% ({status})"
    return "AC Power / No battery detected"


def read_temps() -> str:
    items = []
    for zone in sorted(glob.glob("/sys/class/thermal/thermal_zone*")):
        temp_file = os.path.join(zone, "temp")
        type_file = os.path.join(zone, "type")
        if os.path.exists(temp_file):
            try:
                val = int(open(temp_file, encoding="utf-8").read().strip()) / 1000.0
                name = open(type_file, encoding="utf-8").read().strip() if os.path.exists(type_file) else os.path.basename(zone)
                items.append(f"{name}: {val:.1f} C")
            except ValueError:
                pass
    return " | ".join(items) if items else "No thermal sensors reported"


class DarkosMonitor(Gtk.Window):
    def __init__(self) -> None:
        super().__init__(title="DARKOS System Monitor")
        self.set_default_size(780, 520)
        self.set_border_width(12)

        box = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=8)
        self.add(box)

        self.cpu_lbl = Gtk.Label(xalign=0)
        self.mem_lbl = Gtk.Label(xalign=0)
        self.disk_lbl = Gtk.Label(xalign=0)
        self.net_lbl = Gtk.Label(xalign=0)
        self.bat_lbl = Gtk.Label(xalign=0)
        self.temp_lbl = Gtk.Label(xalign=0)
        for lbl in (self.cpu_lbl, self.mem_lbl, self.disk_lbl, self.net_lbl, self.bat_lbl, self.temp_lbl):
            box.pack_start(lbl, False, False, 0)

        self.proc_store = Gtk.ListStore(int, str, float, float)
        tree = Gtk.TreeView(model=self.proc_store)
        for i, title in enumerate(("PID", "Process", "CPU %", "Memory %")):
            col = Gtk.TreeViewColumn(title, Gtk.CellRendererText(), text=i)
            col.set_resizable(True)
            tree.append_column(col)
        scroll = Gtk.ScrolledWindow()
        scroll.add(tree)
        box.pack_start(scroll, True, True, 0)

        self._prev_net = psutil.net_io_counters()
        self._update()
        GLib.timeout_add_seconds(2, self._update)

    def _update(self) -> bool:
        cpu = psutil.cpu_percent(interval=None)
        vm = psutil.virtual_memory()
        sw = psutil.swap_memory()
        du = psutil.disk_usage("/")
        net = psutil.net_io_counters()
        rx_kb = (net.bytes_recv - self._prev_net.bytes_recv) / 2048.0
        tx_kb = (net.bytes_sent - self._prev_net.bytes_sent) / 2048.0
        self._prev_net = net

        self.cpu_lbl.set_text(f"CPU Usage: {cpu:.1f}%  ({psutil.cpu_count()} cores)")
        self.mem_lbl.set_text(
            f"RAM: {vm.used // (1024*1024)} MB / {vm.total // (1024*1024)} MB ({vm.percent:.1f}%)   "
            f"Swap/ZRAM: {sw.used // (1024*1024)} MB / {sw.total // (1024*1024)} MB"
        )
        self.disk_lbl.set_text(
            f"Root Disk (/): {du.used // (1024**3)} GB / {du.total // (1024**3)} GB ({du.percent:.1f}%)"
        )
        self.net_lbl.set_text(f"Network: RX {max(0.0, rx_kb):.1f} KB/s | TX {max(0.0, tx_kb):.1f} KB/s")
        self.bat_lbl.set_text(f"Battery: {read_battery()}")
        self.temp_lbl.set_text(f"Thermals: {read_temps()}")

        procs = []
        for p in psutil.process_iter(["pid", "name", "cpu_percent", "memory_percent"]):
            try:
                info = p.info
                procs.append((info["pid"], info["name"] or "", info["cpu_percent"] or 0.0, info["memory_percent"] or 0.0))
            except (psutil.NoSuchProcess, psutil.AccessDenied):
                continue
        procs.sort(key=lambda r: r[3], reverse=True)
        self.proc_store.clear()
        for pid, name, c, m in procs[:40]:
            self.proc_store.append([pid, name, round(c, 1), round(m, 1)])
        return True


def main() -> None:
    win = DarkosMonitor()
    win.connect("destroy", Gtk.main_quit)
    win.show_all()
    Gtk.main()


if __name__ == "__main__":
    main()
