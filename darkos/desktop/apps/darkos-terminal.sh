#!/usr/bin/env bash
# DARKOS X86 Real Terminal Launcher (Stage 9)
# Wraps xfce4-terminal with real Bash shell, multi-tabs, history, and Black/Gold/Red theme.
set -euo pipefail

CONFIG_SRC="/etc/skel/.config/xfce4/terminal/terminalrc"
USER_CFG="${HOME}/.config/xfce4/terminal/terminalrc"

if [[ ! -f "${USER_CFG}" && -f "${CONFIG_SRC}" ]]; then
  mkdir -p "$(dirname "${USER_CFG}")"
  cp "${CONFIG_SRC}" "${USER_CFG}"
fi

exec xfce4-terminal --title="DARKOS Terminal — Bash (i386)" "$@"
