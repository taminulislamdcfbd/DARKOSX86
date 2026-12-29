# DARKOS X86 External Build Instructions

Because building a real bootable 32-bit Linux ISO requires root loop mounts, `debootstrap`, `mksquashfs`, `xorriso`, `isolinux`, and `qemu-system-i386`, perform the ISO build on a **Debian 12 (or Ubuntu 22.04/24.04) Linux machine or VM** with at least 15 GB free disk space and internet access.

## 1. Install Build Host Prerequisites

```bash
sudo apt-get update
sudo apt-get install -y \
  debootstrap squashfs-tools xorriso isolinux syslinux-common \
  grub-pc-bin grub-common mtools qemu-system-x86 \
  python3 curl imagemagick
```

## 2. Extract and Verify DARKOS Source Archive

Download `darkos-x86-source.tar.gz` from the portal, then:

```bash
tar -xzf darkos-x86-source.tar.gz
cd darkos
chmod +x scripts/*.sh kernel/*.sh base/*.sh base/hooks/*.sh live/*.sh live/scripts/*.sh desktop/*.sh desktop/apps/*.sh drivers/*.sh optimization/*.sh recovery/*.sh
./scripts/verify-repo.sh
./scripts/check-deps.sh
```

## 3. Build `DARKOS-X86.iso`

```bash
# Standard build (uses Debian Bookworm linux-image-686 binary kernel)
sudo ./scripts/build-iso.sh

# Optional: compile custom Linux 6.1 LTS i686 kernel from kernel/darkos-i686.config
# sudo apt-get install -y build-essential bison flex libssl-dev libelf-dev bc gcc-multilib libc6-dev-i386
# sudo BUILD_CUSTOM_KERNEL=1 ./scripts/build-iso.sh
```

Outputs created in `out/`:
- `DARKOS-X86.iso`
- `DARKOS-X86.iso.sha256`

## 4. Test Legacy BIOS Boot in QEMU

```bash
./scripts/test-qemu.sh out/DARKOS-X86.iso
```
