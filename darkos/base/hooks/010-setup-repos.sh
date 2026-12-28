#!/usr/bin/env bash
set -euo pipefail

# Configure official Debian 12 Bookworm 32-bit (i386) repositories
cat >/etc/apt/sources.list <<EOF
deb [arch=i386] ${BASE_MIRROR} ${BASE_SUITE} ${BASE_COMPONENTS}
deb [arch=i386] ${BASE_MIRROR} ${BASE_SUITE}-updates ${BASE_COMPONENTS}
deb [arch=i386] ${BASE_SECURITY_MIRROR} ${BASE_SUITE}-security ${BASE_COMPONENTS}
EOF

# Guarantee 32-bit native architecture; reject accidental amd64 additions
dpkg --add-architecture i386
echo 'APT::Architectures { "i386"; };' >/etc/apt/apt.conf.d/01darkos-arch
echo 'APT::Install-Recommends "false";' >/etc/apt/apt.conf.d/02darkos-minimal
echo 'APT::Install-Suggests "false";' >/etc/apt/apt.conf.d/03darkos-minimal

apt-get update
