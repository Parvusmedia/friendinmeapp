#!/usr/bin/env python3
"""Calentamiento gradual de correo @friendinme.app.

Lee credenciales y destinatarios desde un fichero env (no versionar secretos).
Estado en STATE_FILE para ramp-up por día desde START_DATE.

Uso:
  python3 scripts/mail-warmup.py           # envío según plan del día
  python3 scripts/mail-warmup.py --dry-run # solo muestra el plan
"""

from __future__ import annotations

import argparse
import json
import os
import smtplib
import ssl
import sys
from datetime import date, datetime, timezone
from email.message import EmailMessage
from email.utils import formatdate, make_msgid
from pathlib import Path


DEFAULT_SMTP_HOST = "mail.friendinme.app"
DEFAULT_SMTP_PORT = 465


def load_env_file(path: Path) -> dict[str, str]:
    data: dict[str, str] = {}
    if not path.is_file():
        raise SystemExit(f"Falta fichero de config: {path}")
    for raw in path.read_text(encoding="utf-8").splitlines():
        line = raw.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue
        key, val = line.split("=", 1)
        data[key.strip()] = val.strip().strip('"').strip("'")
    return data


def parse_mailboxes(cfg: dict[str, str]) -> list[tuple[str, str, str]]:
    """MAILBOXES=addr:pass|addr:pass  o claves MAIL_1_ADDR / MAIL_1_PASS / MAIL_1_NAME."""
    out: list[tuple[str, str, str]] = []
    raw = cfg.get("MAILBOXES", "").strip()
    if raw:
        for part in raw.split("|"):
            part = part.strip()
            if not part:
                continue
            bits = part.split(":", 2)
            if len(bits) < 2:
                raise SystemExit(f"MAILBOXES inválido: {part!r}")
            addr, password = bits[0].strip(), bits[1].strip()
            name = bits[2].strip() if len(bits) > 2 else addr.split("@")[0].title()
            out.append((addr, password, name))
        return out
    i = 1
    while True:
        addr = cfg.get(f"MAIL_{i}_ADDR", "").strip()
        password = cfg.get(f"MAIL_{i}_PASS", "").strip()
        if not addr:
            break
        if not password:
            raise SystemExit(f"Falta MAIL_{i}_PASS")
        name = cfg.get(f"MAIL_{i}_NAME", addr.split("@")[0].title()).strip()
        out.append((addr, password, name))
        i += 1
    if not out:
        raise SystemExit("Configura MAILBOXES o MAIL_1_ADDR/MAIL_1_PASS")
    return out


def day_index(start: date, today: date) -> int:
    return max(0, (today - start).days)


def plan_for_day(day: int) -> int:
    """Cuántos emails enviar hoy (ramp-up suave)."""
    if day < 0:
        return 0
    if day <= 4:
        return 1
    if day <= 13:
        return 2
    if day <= 20:
        return 2
    # Tras 3 semanas: 1 correo laborable equivalente (el cron decide días)
    return 1


def build_message(
    *,
    from_addr: str,
    from_name: str,
    to_addr: str,
    day: int,
    seq: int,
) -> EmailMessage:
    msg = EmailMessage()
    msg["Subject"] = f"FriendInMe — chequeo de correo (día {day + 1})"
    msg["From"] = f"{from_name} <{from_addr}>"
    msg["To"] = to_addr
    msg["Reply-To"] = "info@friendinme.app"
    msg["Date"] = formatdate(localtime=True)
    msg["Message-ID"] = make_msgid(domain="friendinme.app")
    msg["List-Unsubscribe"] = f"<mailto:{from_addr}?subject=unsubscribe>"
    msg.set_content(
        f"Hola,\n\n"
        f"Este es un correo automático de calentamiento de FriendInMe "
        f"(día {day + 1} del plan, envío #{seq + 1}).\n\n"
        f"Para ayudar a Gmail a confiar en el dominio:\n"
        f"1) Si está en spam → «No es spam».\n"
        f"2) Añade info@friendinme.app y noreply@friendinme.app a contactos.\n"
        f"3) Responde a este mensaje con un «ok» (una palabra basta).\n\n"
        f"Web: https://friendinme.app\n\n"
        f"— FriendInMe (sistema de correo)\n"
    )
    return msg


def send_one(
    *,
    host: str,
    port: int,
    use_ssl: bool,
    mailbox: tuple[str, str, str],
    to_addr: str,
    day: int,
    seq: int,
    dry_run: bool,
) -> None:
    addr, password, name = mailbox
    msg = build_message(from_addr=addr, from_name=name, to_addr=to_addr, day=day, seq=seq)
    print(f"{'[dry-run] ' if dry_run else ''}→ {addr} → {to_addr} | {msg['Subject']}")
    if dry_run:
        return
    ctx = ssl.create_default_context()
    if use_ssl or port == 465:
        with smtplib.SMTP_SSL(host, port, context=ctx, timeout=45) as smtp:
            smtp.login(addr, password)
            smtp.send_message(msg)
    else:
        with smtplib.SMTP(host, port, timeout=45) as smtp:
            smtp.ehlo()
            smtp.starttls(context=ctx)
            smtp.ehlo()
            smtp.login(addr, password)
            smtp.send_message(msg)


def load_state(path: Path) -> dict:
    if not path.is_file():
        return {"sent_dates": [], "total_sent": 0}
    return json.loads(path.read_text(encoding="utf-8"))


def save_state(path: Path, state: dict) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(state, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")


def main() -> int:
    parser = argparse.ArgumentParser(description="Calentamiento correo FriendInMe")
    parser.add_argument(
        "--config",
        default=os.environ.get("MAIL_WARMUP_ENV", "/home/cursorbot/mail-warmup.env"),
    )
    parser.add_argument("--dry-run", action="store_true")
    parser.add_argument("--force", action="store_true", help="Ignora tope de 1 ejecución/día")
    args = parser.parse_args()

    cfg = load_env_file(Path(args.config))
    if cfg.get("ENABLED", "true").lower() in {"0", "false", "no", "off"}:
        print("Warmup desactivado (ENABLED=false)")
        return 0

    recipients = [r.strip() for r in cfg.get("RECIPIENTS", "").split(",") if r.strip()]
    if not recipients:
        raise SystemExit("RECIPIENTS vacío")

    mailboxes = parse_mailboxes(cfg)
    start = date.fromisoformat(cfg.get("START_DATE", date.today().isoformat()))
    today = date.today()
    day = day_index(start, today)
    count = plan_for_day(day)

    # Tras día 21, solo lun/mié/vie
    if day > 20 and today.weekday() not in {0, 2, 4}:
        print(f"Día {day + 1}: fuera de lun/mié/vie — skip")
        return 0

    end_after = int(cfg.get("END_AFTER_DAYS", "45"))
    if day >= end_after:
        print(f"Plan terminado (día {day + 1} >= {end_after}). Pon ENABLED=false o sube END_AFTER_DAYS.")
        return 0

    state_path = Path(cfg.get("STATE_FILE", "/home/cursorbot/mail-warmup-state.json"))
    state = load_state(state_path)
    today_s = today.isoformat()
    if today_s in state.get("sent_dates", []) and not args.force and not args.dry_run:
        print(f"Ya se envió hoy ({today_s}). Usa --force para repetir.")
        return 0

    host = cfg.get("SMTP_HOST", DEFAULT_SMTP_HOST)
    port = int(cfg.get("SMTP_PORT", str(DEFAULT_SMTP_PORT)))
    use_ssl = cfg.get("SMTP_SSL", "true").lower() in {"1", "true", "yes"}

    print(
        f"Warmup día {day + 1}/{end_after} | envíos={count} | "
        f"destinatarios={len(recipients)} | buzones={len(mailboxes)}"
    )

    sent = 0
    for i in range(count):
        mailbox = mailboxes[(day + i) % len(mailboxes)]
        to_addr = recipients[i % len(recipients)]
        try:
            send_one(
                host=host,
                port=port,
                use_ssl=use_ssl,
                mailbox=mailbox,
                to_addr=to_addr,
                day=day,
                seq=i,
                dry_run=args.dry_run,
            )
            sent += 1
        except Exception as exc:  # noqa: BLE001
            print(f"FAIL {mailbox[0]} → {to_addr}: {type(exc).__name__}: {exc}", file=sys.stderr)

    if not args.dry_run and sent:
        dates = list(state.get("sent_dates", []))
        if today_s not in dates:
            dates.append(today_s)
        state["sent_dates"] = dates[-60:]
        state["total_sent"] = int(state.get("total_sent", 0)) + sent
        state["last_run"] = datetime.now(timezone.utc).isoformat()
        save_state(state_path, state)
        print(f"OK enviados={sent} total_acumulado={state['total_sent']}")
    return 0 if sent or args.dry_run or count == 0 else 1


if __name__ == "__main__":
    raise SystemExit(main())
