# Dominio canónico: friendinme.app

**Estado:** cutover activo — `friendinme.pmediaplus.com` redirige 301 a `https://friendinme.app`.

## Arquitectura (no confundir con Plesk)

| Servidor | IP | Rol |
|----------|-----|-----|
| Ubuntu (FriendInMe) | `87.106.194.137` | Nginx + API + Next + PostgreSQL + Certbot |
| Plesk | `82.223.3.205` | Otros dominios; **no** aloja FriendInMe |

`friendinme.app` se gestiona en **PiensaSolutions** (`ns97` / `ns98.piensasolutions.com`), no en Plesk.

## DNS

| Tipo | Nombre / Host | Valor | TTL |
|------|---------------|-------|-----|
| **A** | `@` (o en blanco / `friendinme.app`) | `87.106.194.137` | 300–3600 |
| **A** | `www` | `87.106.194.137` | 300–3600 |

```bash
dig +short friendinme.app A
# Debe devolver: 87.106.194.137
```

## SSL

```bash
sudo certbot --nginx -d friendinme.app -d www.friendinme.app
sudo nginx -t && sudo systemctl reload nginx
```

## Cutover legacy (ya en `deploy/nginx-friendinme.conf`)

`friendinme.pmediaplus.com` (80 y 443) hace `return 301 https://friendinme.app$request_uri`.

Aplicar en el VPS:

```bash
/opt/apps/friendinme/deploy/apply-nginx.sh
# o tras merge a main: GitHub Actions (si sudoers incluye nginx; ver GITHUB.md)
```

Comprobar:

```bash
curl -sI https://friendinme.pmediaplus.com | head -5
# Location: https://friendinme.app/
curl -s https://friendinme.app/api/health
```

## Refuerzo en Next.js

`frontend/middleware.ts` redirige por `Host` legacy → `friendinme.app` por si Nginx aún no se ha recargado.
