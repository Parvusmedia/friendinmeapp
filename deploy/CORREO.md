# Correo @friendinme.app

| Rol | Dónde |
|-----|--------|
| Web | Ubuntu `87.106.194.137` |
| Correo (Plesk) | `82.223.3.205` — host `mail.friendinme.app` |
| DNS | PiensaSolutions |

## SMTP app

- **Host SMTP:** `mail.dataformedia.com` (certificado TLS válido).  
  `mail.friendinme.app` apunta al mismo IP, pero el cert **no** incluye ese nombre → error de verificación SSL.
- Puertos: **465 SSL** (`SMTP_SSL=true`) o **587 STARTTLS** (submission activo).

Credenciales de buzones: `deploy/CORREO_BUZONES.md` (local, **gitignored** — no subir a GitHub).

Variables: ver `backend/.env.example` y [GITHUB.md](./GITHUB.md#smtp-emails).
