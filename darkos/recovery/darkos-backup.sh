#!/usr/bin/env bash
# DARKOS X86 Basic User Data Backup Utility
set -euo pipefail

SRC_DIR="${1:-/home}"
OUT_DIR="${2:-/var/backups/darkos}"
mkdir -p "${OUT_DIR}"

STAMP="$(date -u '+%Y%m%d-%H%M%S')"
ARCHIVE="${OUT_DIR}/darkos-backup-${STAMP}.tar.gz"

echo "[DARKOS Backup] Archiving ${SRC_DIR} -> ${ARCHIVE}"
tar -czf "${ARCHIVE}" --exclude='*/.cache' --exclude='*/Downloads/*.iso' "${SRC_DIR}"
sha256sum "${ARCHIVE}" >"${ARCHIVE}.sha256"
echo "[DARKOS Backup] Completed. Checksum written to ${ARCHIVE}.sha256"
ls -lh "${ARCHIVE}"
