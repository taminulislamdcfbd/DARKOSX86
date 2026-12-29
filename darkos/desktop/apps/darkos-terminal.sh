#!/usr/bin/env bash
# DARKOS 11 Linux Terminal — Full Debian Bash environment for cybersecurity & scripting
set -euo pipefail

CONFIG_SRC="/etc/skel/.config/xfce4/terminal/terminalrc"
USER_CFG="${HOME}/.config/xfce4/terminal/terminalrc"

if [[ ! -f "${USER_CFG}" && -f "${CONFIG_SRC}" ]]; then
  mkdir -p "$(dirname "${USER_CFG}")"
  cp "${CONFIG_SRC}" "${USER_CFG}"
fi

# Show a crisp Windows Terminal-style cybersecurity welcome line inside interactive shell
INIT_RC="/tmp/darkos-bashrc-${USER}.sh"
cat >"${INIT_RC}" <<'EOF'
if [[ -f "${HOME}/.bashrc" ]]; then
  source "${HOME}/.bashrc"
fi
clear
printf "\033[1;36mDARKOS 11 Linux Terminal\033[0m — Debian 12 (i386) Bash\n"
printf "\033[0;37mCyber tools ready: nmap  tcpdump  tshark  whois  dig  nc  mtr  lynis  ufw  curl  python3  git\033[0m\n\n"
EOF

if [[ "$#" -gt 0 ]]; then
  exec xfce4-terminal --title="Terminal — DARKOS Linux Bash" "$@"
fi
exec xfce4-terminal --title="Terminal — DARKOS Linux Bash" -e "bash --rcfile ${INIT_RC}"
