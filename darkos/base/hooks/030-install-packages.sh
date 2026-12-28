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

# Generate bilingual locales (English + Bengali) now that locales package is installed
touch /etc/locale.gen
sed -i 's/^# *en_US.UTF-8 UTF-8/en_US.UTF-8 UTF-8/' /etc/locale.gen
sed -i 's/^# *bn_BD.UTF-8 UTF-8/bn_BD.UTF-8 UTF-8/' /etc/locale.gen
grep -qxF 'en_US.UTF-8 UTF-8' /etc/locale.gen || echo 'en_US.UTF-8 UTF-8' >>/etc/locale.gen
grep -qxF 'bn_BD.UTF-8 UTF-8' /etc/locale.gen || echo 'bn_BD.UTF-8 UTF-8' >>/etc/locale.gen
locale-gen

# Create default live user (no hardcoded production password; Live login only)
if ! id "${LIVE_USERNAME}" >/dev/null 2>&1; then
  useradd -m -s /bin/bash -G "${LIVE_USER_GROUPS}" "${LIVE_USERNAME}"
  echo "${LIVE_USERNAME}:darkos" | chpasswd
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

# Apply desktop, drivers, installer, apps, recovery & optimization
bash /tmp/darkos-build/desktop/configure-desktop.sh
bash /tmp/darkos-build/optimization/tune-3gb-ram.sh
