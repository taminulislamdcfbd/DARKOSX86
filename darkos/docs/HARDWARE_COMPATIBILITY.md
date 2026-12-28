# HP Compaq nx7300 Hardware Compatibility Report

**Target Architecture:** x86 32-bit (`i386` / `i686`)  
**Kernel Target:** Debian 12 Bookworm `linux-image-686` (or custom `darkos-i686.config` Linux 6.1 LTS)

| Subsystem | Expected nx7300 Hardware | Linux Module / Driver | Status in Source | Notes |
| --- | --- | --- | --- | --- |
| CPU | Intel Core Duo / Core 2 Duo / Celeron M | `i686` (non-PAE default) | Configured | Override `DARKOS_KERNEL_FLAVOR=686-pae` for PAE-only units. |
| Chipset / RAM | Intel 945GM / 3 GB RAM | `HIGHMEM4G`, `zram` LZ4 | Configured | 1.5 GB ZRAM swap + `earlyoom` keeps desktop responsive. |
| Graphics | Intel GMA 950 | `i915` + `xserver-xorg-video-intel` | Configured | UXA + TearFree; XFCE compositing disabled by default. |
| Audio | AD1981HD (ICH7 HDA) | `snd_hda_intel` + PulseAudio | Configured | Standard in-tree module. |
| Ethernet | Broadcom BCM5901M / Intel PRO/100 | `tg3` / `e100` | Configured | Out-of-the-box wired LAN support. |
| Wi-Fi (Intel) | Intel PRO/Wireless 3945ABG | `iwl3945` + `firmware-iwlwifi` | Configured | Firmware included in manifest. |
| Wi-Fi (Broadcom) | Broadcom BCM4311 | `b43` + `firmware-b43-installer` | Advisory | Connect Ethernet once and install via DARKOS STORE. |
| Storage | Intel ICH7-M SATA/PATA | `ata_piix`, `ahci` | Configured | Legacy BIOS MBR boot via GRUB2 `i386-pc`. |
| Touchpad & Keys | PS/2 Keyboard & Synaptics | `atkbd`, `psmouse`, `libinput` | Configured | Tap/scroll works in XFCE Mouse Settings. |
| Battery / ACPI | HP WMI / Smart Battery | `hp_wmi`, `battery`, `ac`, `thermal` | Configured | Live status read in `DARKOS System Monitor`. |
| USB | Intel ICH7 USB 2.0 | `ehci_pci`, `uhci_hcd` | Configured | Bootable via Legacy BIOS USB. |

*Note: Physical hardware testing on an actual HP Compaq nx7300 has not been performed inside the build container.*
