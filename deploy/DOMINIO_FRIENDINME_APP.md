# Dominio canónico: friendinme.app

**Estado:** DNS A de `friendinme.app` / `www` → Ubuntu (`87.106.194.137`).  
**Siguiente:** emitir SSL con Certbot en el VPS (o workflow `SSL friendinme.app`).

## Arquitectura (no confundir con Plesk)

| Servidor | IP | Rol |
|----------|-----|-----|
| Ubuntu (FriendInMe) | `87.106.194.137` | Nginx + API + Next + PostgreSQL + Certbot |
| Plesk | `82.223.3.205` | Otros dominios; **no** aloja FriendInMe |

`friendinme.app` se gestiona en **PiensaSolutions** (`ns97` / `ns98.piensasolutions.com`), no en Plesk.

## 1. DNS (hazlo tú en el panel del dominio)

En el panel DNS de **friendinme.app** (PiensaSolutions / Arsys):

| Tipo | Nombre / Host | Valor | TTL |
|------|---------------|-------|-----|
| **A** | `@` (o en blanco / `friendinme.app`) | `87.106.194.137` | 300–3600 |
| **A** | `www` | `87.106.194.137` | 300–3600 |

Comprobar (puede tardar minutos):

```bash
dig +short friendinme.app A
# Debe devolver: 87.106.194.137

dig +short www.friendinme.app A
# Debe devolver: 87.106.194.137
```

## 2. SSL en el VPS Ubuntu (IONOS `87.106.194.137`)

Con el DNS ya en esa IP, en el VPS como root/`sudo`:

```bash
sudo certbot --nginx -d friendinme.app -d www.friendinme.app
sudo nginx -t && sudo systemctl reload nginx
```

Opcional tras merge: Actions → workflow **SSL friendinme.app** → Run workflow  
(requiere sudo NOPASSWD de `cursorbot` para `certbot`, `nginx -t` y `systemctl reload nginx`).

Comprobar:

```bash
curl -sI https://friendinme.app | head -5
curl -s https://friendinme.app/api/health
# esperado: HTTP/2 200 y {"status":"ok",...}
```

## 3. Cutover: redirigir el subdominio viejo

Cuando `https://friendinme.app` funcione con SSL, en `/etc/nginx/sites-available/friendinme` sustituye el `server` HTTPS de `friendinme.pmediaplus.com` por solo redirect:

```nginx
server {
    listen 443 ssl http2;
    listen [::]:443 ssl http2;
    server_name friendinme.pmediaplus.com;
    ssl_certificate     /etc/letsencrypt/live/friendinme.pmediaplus.com/fullchain.pem;
    ssl_certificate_key /etc/letsencrypt/live/friendinme.pmediaplus.com/privkey.pem;
    include /etc/letsencrypt/options-ssl-nginx.conf;
    return 301 https://friendinme.app$request_uri;
}
```

(El bloque HTTP del legacy ya puede redirigir a `https://friendinme.app$request_uri`.)

```bash
sudo nginx -t && sudo systemctl reload nginx
```

## 4. Ya aplicado en el VPS

- Nginx escucha `friendinme.app` / `www` en el puerto 80
- `CORS_ORIGINS` y `PUBLIC_BASE_URL` apuntan a `https://friendinme.app` (legacy aún permitido)
- Frontend rebuild con `NEXT_PUBLIC_SITE_URL=https://friendinme.app`
- El sitio viejo `https://friendinme.pmediaplus.com` **sigue activo** hasta el cutover
