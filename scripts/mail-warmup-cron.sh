#!/usr/bin/env bash
# Wrapper cron: calentamiento correo FriendInMe
set -euo pipefail
export PATH="/usr/local/bin:/usr/bin:/bin"
LOG_DIR="${MAIL_WARMUP_LOG_DIR:-/home/cursorbot/logs}"
mkdir -p "$LOG_DIR"
LOG="$LOG_DIR/mail-warmup.log"
SCRIPT="${MAIL_WARMUP_SCRIPT:-/opt/apps/friendinme/scripts/mail-warmup.py}"
CONFIG="${MAIL_WARMUP_ENV:-/home/cursorbot/mail-warmup.env}"
{
  echo "==== $(date -Is) ===="
  /usr/bin/python3 "$SCRIPT" --config "$CONFIG"
} >>"$LOG" 2>&1
