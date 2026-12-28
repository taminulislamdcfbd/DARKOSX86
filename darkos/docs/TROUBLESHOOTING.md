# DARKOS X86 Troubleshooting Guide

## Black screen after GRUB boot
- Select **3. Live Session (Safe Graphics / nomodeset)** from the GRUB2 or ISOLINUX boot menu.
- On Intel GMA 950, confirm `/etc/X11/xorg.conf.d/20-intel-gma950.conf` uses `AccelMethod "uxa"` (never `sna` on older 945GM silicon).

## Wi-Fi not showing (Broadcom BCM4311)
- Connect Ethernet cable and run:
  ```bash
  sudo apt-get update
  sudo apt-get install -y firmware-b43-installer
  sudo modprobe -r b43 && sudo modprobe b43
  ```
- Also check hardware wireless switch and `rfkill list`.

## Audio muted or no sound
- Run `alsamixer` and verify `Master` and `PCM` are unmuted (`MM` -> press `M`).
- Restart PulseAudio: `pulseaudio -k && pulseaudio --start`.

## Low RAM or browser sluggishness (3 GB RAM)
- Use **NetSurf** (`netsurf-gtk`) for lightweight browsing (~30 MB RAM) instead of many Firefox tabs.
- Verify ZRAM swap is active: `swapon --show`.
- Keep optional Wine (`wine32`) uninstalled unless needed for a specific 32-bit `.exe`.

## Failed boot or broken packages after update
- Boot from Live USB or select **Recovery Mode** from GRUB.
- Run `sudo darkos-recovery` to inspect logs, repair `dpkg`/`apt`, check ext4 (`fsck -n`), or reinstall GRUB2 Legacy BIOS (`grub-install --target=i386-pc`).
