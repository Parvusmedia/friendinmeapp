#!/usr/bin/env bash
# Copia la config Nginx del repo y recarga. Requiere sudo NOPASSWD (deploy/GITHUB.md).
set -euo pipefail

ROOT="$(cd "$(dirname "$0")/.." && pwd)"
SRC="$ROOT/deploy/nginx-friendinme.conf"
DEST=/etc/nginx/sites-available/friendinme

if [ ! -f "$SRC" ]; then
  echo "ERROR: no existe $SRC" >&2
  exit 1
fi

# Rutas absolutas alineadas con /etc/sudoers.d/friendinme-deploy
sudo /bin/cp "$SRC" "$DEST"
sudo /bin/ln -sf "$DEST" /etc/nginx/sites-enabled/friendinme
sudo /usr/sbin/nginx -t
sudo /bin/systemctl reload nginx
echo "Nginx FriendInMe OK (legacy → friendinme.app)."
