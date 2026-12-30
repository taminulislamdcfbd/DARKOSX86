#!/usr/bin/env bash
set -euo pipefail

MANIFEST="/tmp/darkos-build/config/packages.manifest"
CUSTOM_KERNEL_DIR="/tmp/darkos-build/custom-debs"

# Install 32-bit kernel (prefer custom built DARKOS kernel if present)
if [[ -d "${CUSTOM_KERNEL_DIR}" ]] && ls "${CUSTOM_KERNEL_DIR}"/linux-image-*darkos*.deb >/dev/null 2>&1; then
  echo "[DARKOS Hook] Installing custom compiled i686 kernel..."
  dpkg -i "${CUSTOM_KERNEL_DIR}"/linux-image-*darkos*.deb || apt-get -f install -y
else
  echo "[DARKOS Hook] Installing Debian i386 kernel: ${DARKOS_KERNEL_PKG}"
  apt-get install -y --no-install-recommends "${DARKOS_KERNEL_PKG}"
fi

# Extract non-comment package names from verified manifest
mapfile -t PKGS < <(grep -Ev '^\s*(#|$)' "${MANIFEST}" | awk '{print $1}')

# Double-check every package is available for i386 or all
MISSING=()
VERIFIED=()
for pkg in "${PKGS[@]}"; do
  CAND="$(apt-cache policy "${pkg}" 2>/dev/null | awk '/Candidate:/ {print $2}')"
  if [[ -z "${CAND}" || "${CAND}" == "(none)" ]]; then
    MISSING+=("${pkg}")
  else
    VERIFIED+=("${pkg}")
  fi
done

if [[ "${#MISSING[@]}" -gt 0 ]]; then
  echo "[DARKOS Hook] WARNING: Unavailable i386 packages skipped: ${MISSING[*]}" >&2
fi

apt-get install -y --no-install-recommends "${VERIFIED[@]}"

# Pre-install Broadcom BCM4311 / BCM43xx firmware into /lib/firmware/b43 during ISO build
# so HP Compaq nx7300 built-in Wi-Fi works immediately on first boot without USB adapters.
echo "[DARKOS Hook] Fetching Broadcom b43 firmware for built-in Wi-Fi..."
if ! apt-get install -y --no-install-recommends firmware-b43-installer; then
  echo "[DARKOS Hook] WARN: firmware-b43-installer download failed; retrying once..." >&2
  sleep 3
  apt-get install -y --no-install-recommends firmware-b43-installer || echo "[DARKOS Hook] WARN: Broadcom b43 firmware skipped (install online later)." >&2
fi
apt-get install -y --no-install-recommends firmware-b43legacy-installer || true
if [[ -d /lib/firmware/b43 ]]; then
  echo "[DARKOS Hook] Broadcom b43 firmware files baked into ISO:"
  ls /lib/firmware/b43 | head -n 12
fi

# Generate bilingual locales (English + Bengali) now that locales package is installed
touch /etc/locale.gen
sed -i 's/^# *en_US.UTF-8 UTF-8/en_US.UTF-8 UTF-8/' /etc/locale.gen
sed -i 's/^# *bn_BD.UTF-8 UTF-8/bn_BD.UTF-8 UTF-8/' /etc/locale.gen
grep -qxF 'en_US.UTF-8 UTF-8' /etc/locale.gen || echo 'en_US.UTF-8 UTF-8' >>/etc/locale.gen
grep -qxF 'bn_BD.UTF-8 UTF-8' /etc/locale.gen || echo 'bn_BD.UTF-8 UTF-8' >>/etc/locale.gen
locale-gen

# Create default live user (no hardcoded production password; Live login only)
if ! id "${LIVE_USERNAME}" >/dev/null 2>&1; then
  VALID_GROUPS=()
  IFS=',' read -ra REQ_GROUPS <<< "${LIVE_USER_GROUPS}"
  for grp in "${REQ_GROUPS[@]}"; do
    grp="$(echo "${grp}" | xargs)"
    [[ -z "${grp}" ]] && continue
    if getent group "${grp}" >/dev/null 2>&1; then
      VALID_GROUPS+=("${grp}")
    else
      echo "[DARKOS Hook] Skipping absent group: ${grp}"
    fi
  done
  GROUP_ARG="$(IFS=','; echo "${VALID_GROUPS[*]}")"
  if [[ -n "${GROUP_ARG}" ]]; then
    useradd -m -s /bin/bash -G "${GROUP_ARG}" "${LIVE_USERNAME}"
  else
    useradd -m -s /bin/bash "${LIVE_USERNAME}"
  fi
  echo "${LIVE_USERNAME}:darkos" | chpasswd
  mkdir -p /etc/sudoers.d
  echo "${LIVE_USERNAME} ALL=(ALL) NOPASSWD: ALL" >/etc/sudoers.d/99-darkos-live
  chmod 0440 /etc/sudoers.d/99-darkos-live
fi

# Enable DARKOS services and desktop
systemctl enable darkos-zram.service || true
systemctl enable darkos-hwdetect.service || true
systemctl enable NetworkManager.service || true
systemctl enable lightdm.service || true
systemctl enable ufw.service || true
systemctl enable earlyoom.service || true

# Ensure HTTPS/TLS certificates, MIME database & GSettings schemas are compiled for all browsers
if command -v update-ca-certificates >/dev/null 2>&1; then
  update-ca-certificates || true
fi
if command -v update-mime-database >/dev/null 2>&1; then
  update-mime-database /usr/share/mime || true
fi
if command -v glib-compile-schemas >/dev/null 2>&1; then
  glib-compile-schemas /usr/share/glib-2.0/schemas || true
fi

# Apply desktop, drivers, installer, apps, recovery, Plymouth & optimization
bash /tmp/darkos-build/desktop/configure-desktop.sh
bash /tmp/darkos-build/optimization/tune-3gb-ram.sh

# Register and rebuild initramfs with DARKOS Plymouth boot/shutdown logo animation
if command -v plymouth-set-default-theme >/dev/null 2>&1 && [[ -f /usr/share/plymouth/themes/darkos/darkos.plymouth ]]; then
  plymouth-set-default-theme darkos || true
fi
if command -v update-initramfs >/dev/null 2>&1; then
  if ls /boot/initrd.img-* >/dev/null 2>&1; then
    update-initramfs -u -k all || true
  else
    update-initramfs -c -k all || true
  fi
fi
