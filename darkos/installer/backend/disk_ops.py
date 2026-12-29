"""DARKOS X86 Real Disk, Partition, Filesystem & Bootloader Backend.

Executes real Linux storage utilities (lsblk, parted, mkfs, rsync, chroot,
grub-install) with strict safety checks. Never formats or deletes any disk
unless user_confirmed=True is passed explicitly.
"""

from __future__ import annotations

import json
import os
import re
import subprocess
from dataclasses import dataclass
from typing import Callable, List, Optional


@dataclass
class DiskInfo:
    path: str
    name: str
    size: str
    model: str
    transport: str
    removable: bool
    partitions: List[dict]


def _run(cmd: List[str], check: bool = True) -> subprocess.CompletedProcess:
    return subprocess.run(cmd, check=check, text=True, capture_output=True)


def detect_disks() -> List[DiskInfo]:
    """Detect real physical disks and partitions via lsblk JSON output."""
    result = _run(
        ["lsblk", "-J", "-o", "NAME,PATH,SIZE,MODEL,TRAN,RM,TYPE,FSTYPE,MOUNTPOINT"],
        check=True,
    )
    data = json.loads(result.stdout)
    disks: List[DiskInfo] = []
    for dev in data.get("blockdevices", []):
        if dev.get("type") != "disk":
            continue
        disks.append(
            DiskInfo(
                path=dev.get("path") or f"/dev/{dev['name']}",
                name=dev["name"],
                size=dev.get("size") or "Unknown",
                model=(dev.get("model") or "Generic Disk").strip(),
                transport=dev.get("tran") or "unknown",
                removable=bool(dev.get("rm")),
                partitions=dev.get("children") or [],
            )
        )
    return disks


def validate_username(username: str) -> bool:
    return bool(re.fullmatch(r"[a-z_][a-z0-9_-]{1,31}", username))


def validate_hostname(hostname: str) -> bool:
    return bool(re.fullmatch(r"[a-zA-Z0-9][a-zA-Z0-9-]{0,62}", hostname))


def _format_partition(part_path: str, filesystem: str) -> None:
    if filesystem == "ext4":
        _run(["mkfs.ext4", "-F", "-L", "DARKOS_ROOT", part_path])
    elif filesystem == "btrfs":
        _run(["mkfs.btrfs", "-f", "-L", "DARKOS_ROOT", part_path])
    else:
        raise ValueError(f"Unsupported root filesystem: {filesystem}")


def install_darkos(
    *,
    mode: str,
    target_disk: str,
    root_partition: Optional[str],
    filesystem: str,
    create_swapfile: bool,
    hostname: str,
    fullname: str,
    username: str,
    password: str,
    locale: str,
    timezone: str,
    keyboard: str,
    user_confirmed: bool,
    progress_cb: Callable[[float, str], None],
) -> None:
    """Install the live squashfs root filesystem onto the chosen target disk/partition."""
    if not user_confirmed:
        raise PermissionError("User confirmation is mandatory before formatting any disk.")
    if os.geteuid() != 0:
        raise PermissionError("Installer must execute as root (via pkexec or sudo).")
    if not validate_username(username):
        raise ValueError(f"Invalid username: {username}")
    if not validate_hostname(hostname):
        raise ValueError(f"Invalid hostname: {hostname}")
    if not password or len(password) < 4:
        raise ValueError("Password must be at least 4 characters.")

    squashfs_path = "/run/live/medium/live/filesystem.squashfs"
    if not os.path.exists(squashfs_path):
        raise FileNotFoundError(
            f"Live SquashFS image not found at {squashfs_path}. Boot from DARKOS Live USB to install."
        )

    mount_root = "/mnt/darkos-target"
    squash_mnt = "/mnt/darkos-squash"
    os.makedirs(mount_root, exist_ok=True)
    os.makedirs(squash_mnt, exist_ok=True)

    # Step 1: Partitioning (only in auto mode)
    if mode == "auto":
        progress_cb(0.10, f"Creating Legacy BIOS MBR partition table on {target_disk}...")
        _run(["parted", "-s", target_disk, "mklabel", "msdos"])
        _run(["parted", "-s", target_disk, "mkpart", "primary", filesystem, "1MiB", "100%"])
        _run(["parted", "-s", target_disk, "set", "1", "boot", "on"])
        _run(["udevadm", "settle"])
        root_part = f"{target_disk}p1" if target_disk[-1].isdigit() else f"{target_disk}1"
    else:
        if not root_partition:
            raise ValueError("Manual partitioning mode requires a target root partition.")
        root_part = root_partition

    # Step 2: Format root filesystem
    progress_cb(0.20, f"Formatting {root_part} as {filesystem}...")
    _format_partition(root_part, filesystem)

    # Step 3: Mount target and copy live system
    progress_cb(0.30, "Mounting target filesystem and live image...")
    _run(["mount", root_part, mount_root])
    _run(["mount", "-o", "loop,ro", squashfs_path, squash_mnt])

    try:
        progress_cb(0.45, "Copying DARKOS X86 system files (this takes several minutes)...")
        _run([
            "rsync", "-aHAX", "--numeric-ids",
            "--exclude=/proc/*", "--exclude=/sys/*", "--exclude=/dev/*",
            "--exclude=/tmp/*", "--exclude=/run/*", "--exclude=/mnt/*",
            "--exclude=/etc/xdg/autostart/darkos-live.desktop",
            f"{squash_mnt}/", f"{mount_root}/",
        ])

        for d in ("proc", "sys", "dev", "dev/pts", "tmp", "run", "mnt"):
            os.makedirs(os.path.join(mount_root, d), exist_ok=True)

        # Step 4: Optional swapfile (recommended for 3 GB RAM)
        if create_swapfile:
            progress_cb(0.70, "Creating 2 GB swap file...")
            swap_path = os.path.join(mount_root, "swapfile")
            _run(["dd", "if=/dev/zero", f"of={swap_path}", "bs=1M", "count=2048", "status=none"])
            os.chmod(swap_path, 0o600)
            _run(["mkswap", swap_path])

        # Step 5: Write /etc/fstab using UUID
        progress_cb(0.75, "Generating /etc/fstab...")
        uuid = _run(["blkid", "-s", "UUID", "-o", "value", root_part]).stdout.strip()
        opts = "defaults,noatime" if filesystem == "ext4" else "defaults,compress=zstd,noatime"
        fstab = f"UUID={uuid} / {filesystem} {opts} 0 1\n"
        if create_swapfile:
            fstab += "/swapfile none swap sw,pri=10 0 0\n"
        with open(os.path.join(mount_root, "etc/fstab"), "w", encoding="utf-8") as f:
            f.write(fstab)

        # Step 6: Bind mounts & chroot system configuration
        progress_cb(0.82, "Configuring hostname, locale, timezone, user account...")
        for src, dst in (
            ("/dev", "dev"),
            ("/dev/pts", "dev/pts"),
            ("/proc", "proc"),
            ("/sys", "sys"),
        ):
            _run(["mount", "--bind", src, os.path.join(mount_root, dst)])

        try:
            with open(os.path.join(mount_root, "etc/hostname"), "w", encoding="utf-8") as f:
                f.write(f"{hostname}\n")
            with open(os.path.join(mount_root, "etc/timezone"), "w", encoding="utf-8") as f:
                f.write(f"{timezone}\n")
            _run(["chroot", mount_root, "ln", "-sf", f"/usr/share/zoneinfo/{timezone}", "/etc/localtime"])
            _run(["chroot", mount_root, "update-locale", f"LANG={locale}"])

            with open(os.path.join(mount_root, "etc/default/keyboard"), "w", encoding="utf-8") as f:
                f.write(
                    f'XKBMODEL="pc105"\nXKBLAYOUT="{keyboard}"\nXKBVARIANT=""\nXKBOPTIONS=""\n'
                )

            # Remove live user and live nopasswd sudoers rule
            _run(["chroot", mount_root, "userdel", "-r", "darkos"], check=False)
            live_sudo = os.path.join(mount_root, "etc/sudoers.d/99-darkos-live")
            if os.path.exists(live_sudo):
                os.remove(live_sudo)

            # Create user account with supplied password (include only groups that exist)
            candidate_groups = ["sudo", "audio", "video", "netdev", "plugdev", "cdrom", "dip"]
            valid_groups = []
            for grp in candidate_groups:
                res = _run(["chroot", mount_root, "getent", "group", grp], check=False)
                if res.returncode == 0:
                    valid_groups.append(grp)
            useradd_cmd = [
                "chroot", mount_root, "useradd", "-m", "-s", "/bin/bash",
                "-c", fullname or username,
            ]
            if valid_groups:
                useradd_cmd.extend(["-G", ",".join(valid_groups)])
            useradd_cmd.append(username)
            _run(useradd_cmd)
            subprocess.run(
                ["chroot", mount_root, "chpasswd"],
                input=f"{username}:{password}\n",
                text=True,
                check=True,
            )

            # Step 7: Install GRUB2 Legacy BIOS bootloader to MBR for permanent auto-boot
            progress_cb(0.92, f"Installing GRUB2 Legacy BIOS bootloader to {target_disk}...")
            with open(os.path.join(mount_root, "etc/default/grub"), "w", encoding="utf-8") as f:
                f.write(
                    'GRUB_DEFAULT=0\n'
                    'GRUB_TIMEOUT=2\n'
                    'GRUB_DISTRIBUTOR="DARKOS X86"\n'
                    'GRUB_CMDLINE_LINUX_DEFAULT="quiet splash"\n'
                    'GRUB_CMDLINE_LINUX=""\n'
                    'GRUB_GFXMODE=1024x768,800x600,auto\n'
                    'GRUB_GFXPAYLOAD_LINUX=keep\n'
                    'GRUB_THEME="/boot/grub/themes/darkos/theme.txt"\n'
                )
            _run(["chroot", mount_root, "grub-install", "--target=i386-pc", "--recheck", "--force", target_disk])
            _run(["chroot", mount_root, "plymouth-set-default-theme", "darkos"], check=False)
            _run(["chroot", mount_root, "update-grub"])
            _run(["chroot", mount_root, "update-initramfs", "-u", "-k", "all"])
            progress_cb(1.0, "DARKOS X86 installation completed cleanly.")
        finally:
            for dst in ("dev/pts", "dev", "proc", "sys"):
                _run(["umount", "-lf", os.path.join(mount_root, dst)], check=False)
    finally:
        _run(["umount", "-lf", squash_mnt], check=False)
        _run(["umount", "-lf", mount_root], check=False)
