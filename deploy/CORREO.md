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

## Calentamiento (warmup) automático

Script: `scripts/mail-warmup.py` + cron wrapper `scripts/mail-warmup-cron.sh`.

En el VPS Ubuntu:

- Config (secretos): `/home/cursorbot/mail-warmup.env` (plantilla: `deploy/mail-warmup.env.example`)
- Estado: `/home/cursorbot/mail-warmup-state.json`
- Log: `/home/cursorbot/logs/mail-warmup.log`
- Cron (Europe/Madrid): ~11:15 diario

Plan: días 1–5 → 1 mail/día; 6–21 → 2/día; luego 1 los lun/mié/vie hasta `END_AFTER_DAYS` (45).

Cada correo pide: «No es spam», contactos y **responder «ok»**.

```bash
python3 /opt/apps/friendinme/scripts/mail-warmup.py --dry-run
python3 /opt/apps/friendinme/scripts/mail-warmup.py --force   # un envío extra
```

Desactivar: `ENABLED=false` en el `.env`.

## Entrenar Gmail (manual — no automatizable sin OAuth)

1. Abre los mails de `@friendinme.app` en spam → **No es spam**.
2. Añade a contactos: `info@`, `noreply@`, `hola@`.
3. Responde «ok» a 1–2 mails del warmup (engagement real).
4. Revisa Postmaster Tools a los pocos días.
