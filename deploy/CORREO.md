# Correo @friendinme.app

| Rol | Dónde |
|-----|--------|
| Web | Ubuntu `87.106.194.137` |
| Correo (Plesk) | `82.223.3.205` — host `mail.friendinme.app` |
| DNS | PiensaSolutions |

## SMTP app

- **Host SMTP:** `mail.friendinme.app` (subdominio en Plesk + Let’s Encrypt, SNI en 465/993).
- DNS `A mail` → `82.223.3.205`. El PTR del IP sigue siendo `mail.dataformedia.com` (compartido; no se cambia para no afectar otros dominios).
- Puertos: **465 SSL** (`SMTP_SSL=true`) o **587 STARTTLS**.

Credenciales de buzones: `deploy/CORREO_BUZONES.md` (local, **gitignored** — no subir a GitHub).

Variables: ver `backend/.env.example` y [GITHUB.md](./GITHUB.md#smtp-emails).
