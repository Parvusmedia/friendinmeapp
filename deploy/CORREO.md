# Correo @friendinme.app

| Rol | Dónde |
|-----|--------|
| Web | Ubuntu `87.106.194.137` |
| Correo (Plesk) | `82.223.3.205` — host `mail.friendinme.app` |
| DNS | PiensaSolutions |

## SMTP app

Usar **puerto 465 con SSL** (`SMTP_SSL=true`). En este Plesk **no está activo submission/587**.

Credenciales de buzones: `deploy/CORREO_BUZONES.md` (local, **gitignored** — no subir a GitHub).

Variables: ver `backend/.env.example` y [GITHUB.md](./GITHUB.md#smtp-emails).
