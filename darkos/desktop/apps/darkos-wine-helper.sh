#!/usr/bin/env bash
# DARKOS Optional 32-bit Wine Windows (.exe) Compatibility Helper
# Wine is intentionally NOT preinstalled in the base ISO to conserve 3 GB RAM.
set -euo pipefail

EXE_PATH="${1:-}"

if ! command -v wine >/dev/null 2>&1; then
  if command -v zenity >/dev/null 2>&1; then
    zenity --question --title="DARKOS Wine Compatibility Layer" \
      --text="Wine 32-bit is optional to save RAM and is not currently installed.\n\nInstall wine32 now via DARKOS STORE / APT?" \
      && exec pkexec apt-get install -y wine32
  else
    echo "Wine 32-bit is not installed. Run: sudo apt-get install -y wine32"
  fi
  exit 0
fi

export WINEARCH=win32
export WINEPREFIX="${HOME}/.wine-darkos-x86"

if [[ -z "${EXE_PATH}" ]]; then
  exec winecfg
fi

if [[ ! -f "${EXE_PATH}" ]]; then
  echo "ERROR: File not found: ${EXE_PATH}" >&2
  exit 1
fi

# Inspect architecture header via `file` before launching
FILE_INFO="$(file "${EXE_PATH}")"
if echo "${FILE_INFO}" | grep -q "PE32+"; then
  if command -v zenity >/dev/null 2>&1; then
    zenity --warning --title="64-bit Windows Executable Detected" \
      --text="This file is a 64-bit Windows executable (PE32+).\nDARKOS X86 is strictly 32-bit (i386/i686) and cannot run 64-bit EXE files."
  fi
  echo "ERROR: 64-bit PE32+ executable unsupported on 32-bit DARKOS X86." >&2
  exit 1
fi

if command -v zenity >/dev/null 2>&1; then
  zenity --question --title="Run 32-bit Windows Application" \
    --text="Launch with Wine 32-bit?\n\nFile: $(basename "${EXE_PATH}")\n\nCompatibility note: Not all Windows .exe applications work under Wine." \
    || exit 0
fi

exec wine "${EXE_PATH}"
