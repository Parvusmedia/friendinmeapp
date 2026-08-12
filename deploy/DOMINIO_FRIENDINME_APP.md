# Dominio canónico: friendinme.app

**Estado (2026-08-12):** operativo.

| Pieza | Estado |
|-------|--------|
| DNS A `@` / `www` → `87.106.194.137` | OK |
| HTTPS `friendinme.app` (Let’s Encrypt) | OK (válido hasta ~2026-11-10) |
| `/api/health` | OK |
| Cutover `friendinme.pmediaplus.com` → `https://friendinme.app` | OK (HTTP + HTTPS 301) |

## Arquitectura (no confundir con Plesk)

| Servidor | IP | Rol |
|----------|-----|-----|
| Ubuntu IONOS (FriendInMe) | `87.106.194.137` | Nginx + API + Next + PostgreSQL + Certbot — **SSH puerto 2222** |
| Plesk | `82.223.3.205` | Otros dominios; **no** alojo FriendInMe |

`friendinme.app` se gestiona en **PiensaSolutions** (`ns97` / `ns98.piensasolutions.com`), no en Plesk.

## DNS (referencia)

| Tipo | Nombre / Host | Valor |
|------|---------------|-------|
| **A** | `@` | `87.106.194.137` |
| **A** | `www` | `87.106.194.137` |

```bash
dig +short friendinme.app A
# 87.106.194.137
```

## SSL / renovación

Certbot ya emitió el cert. Renovación habitual:

```bash
sudo certbot renew
# o, si hace falta reinstalar vhost:
sudo certbot --nginx -d friendinme.app -d www.friendinme.app
sudo nginx -t && sudo systemctl reload nginx
```

Comprobar:

```bash
curl -sI https://friendinme.app | head -5
curl -s https://friendinme.app/api/health
```

## Legacy

`friendinme.pmediaplus.com` redirige a `https://friendinme.app$request_uri` (HTTP y HTTPS).  
Plantilla en repo: `deploy/nginx-friendinme.conf`.

## Notas operativas

- Código: `/opt/apps/friendinme`, usuario `cursorbot`
- Cloud Agents de Cursor **no** heredan el SSH local; para ops en VPS usar agente local o secrets SSH en el entorno cloud
- `CORS_ORIGINS` / `PUBLIC_BASE_URL` / `NEXT_PUBLIC_SITE_URL` → `https://friendinme.app`
