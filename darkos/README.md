# DARKOS X86 — Complete 32-Bit Linux Distribution Source

**Developer:** DarkNet Cyber Force BD  
**Architecture:** x86 32-bit (`i386` / `i686`)  
**Upstream Base:** Debian 12 (Bookworm) `i386` (official 32-bit kernel, APT repo & LTS security support)  
**Target Hardware:** HP Compaq nx7300 (Intel 945GM / GMA 950, 3 GB RAM, Legacy BIOS MBR)

> **Build Environment Notice:** This repository contains the complete, real distribution source code, kernel configuration, bootloader configs, GTK3 graphical installer, desktop environment configs, security workspace, hardware drivers, recovery utilities, and ISO build pipeline. Compiling `DARKOS-X86.iso` requires a root-enabled Debian/Ubuntu Linux host with `debootstrap`, `squashfs-tools`, `xorriso`, `isolinux`, and `qemu-system-x86` installed.

## Directory Structure

- `config/` — Stage 1 architecture selection (`architecture.conf`), OS release branding (`darkos-release`), and verified 32-bit package manifest (`packages.manifest`).
- `kernel/` — Stage 2 Linux 6.1 LTS `i686` Kconfig fragment, kernel `.deb` builder (`build-kernel.sh`), and `sysctl-darkos.conf`.
- `boot/` — Stage 3 GRUB2 Legacy BIOS config & Obsidian theme, ISOLINUX hybrid boot config, and lightweight Plymouth script.
- `base/` — Stage 4 `debootstrap` `i386` rootfs builder, ordered hooks (`010`–`040`), and systemd units (`darkos-zram`, `darkos-hwdetect`).
- `live/` — Stage 5 SquashFS assembler, live installer autostart trigger, and safe USB writer (`darkos-usb-flash.sh`).
- `installer/` — Stage 6 bilingual Bengali/English GTK3 graphical installer (`darkos_installer.py`) with real `lsblk`/`parted`/`mkfs`/`grub-install` backend.
- `desktop/` — Stage 7–12 XFCE4 Windows-style Black/Gold/Red theme, LightDM greeter, `DARKOS STORE`, optional Wine 32-bit helper, `DARKOS Security Center` (12 authorized categories), Terminal, Thunar custom actions, Firefox-ESR prefs, System Settings, System Monitor, and Update Center.
- `drivers/` — Stage 11 HP Compaq nx7300 hardware mapping, Intel GMA 950 Xorg config, boot-time `darkos-hwdetect.sh`, and firmware manifest.
- `optimization/` — Stage 13 3 GB RAM tuning (`tune-3gb-ram.sh`, ZRAM LZ4, `earlyoom`, disabled services list).
- `recovery/` — Stage 17 interactive CLI recovery utility and `tar.gz` + SHA-256 backup tool.
- `scripts/` — Stage 14–15 `build-iso.sh`, `check-deps.sh`, `verify-repo.sh`, and `test-qemu.sh`.
- `branding/` — Custom logo emblem and obsidian/gold/red desktop wallpaper assets.
- `docs/` — Installation Guide, Hardware Compatibility Report, Troubleshooting Guide, and Build Instructions.

## Quick Verification & Build (on Debian/Ubuntu Build Host)

```bash
chmod +x scripts/*.sh kernel/*.sh base/*.sh base/hooks/*.sh live/*.sh live/scripts/*.sh desktop/*.sh desktop/apps/*.sh drivers/*.sh optimization/*.sh recovery/*.sh
./scripts/verify-repo.sh
./scripts/check-deps.sh
sudo ./scripts/build-iso.sh
# Optional: compile custom 6.1 LTS i686 kernel instead of Debian binary kernel:
# sudo BUILD_CUSTOM_KERNEL=1 ./scripts/build-iso.sh
# Test in QEMU Legacy BIOS (3 GB RAM):
./scripts/test-qemu.sh out/DARKOS-X86.iso
```

## Important Honest Testing Disclosure

Static syntax verification (`bash -n`, `py_compile`, XML parsing, and manifest architecture checks) executes directly in this workspace via `./scripts/verify-repo.sh`. Full ISO generation, real USB boot, HDD/SSD installation, and QEMU Legacy BIOS boot testing **have not been executed** in the sandboxed gVisor container because `debootstrap`, `mksquashfs`, `xorriso`, `isolinux`, and `qemu-system-i386` are unavailable there. Run `./scripts/build-iso.sh` and `./scripts/test-qemu.sh` on a Debian/Ubuntu host before claiming boot/install verification.
