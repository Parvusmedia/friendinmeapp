import logging
import smtplib
import ssl
from email.message import EmailMessage
from email.utils import formatdate, make_msgid, parseaddr

from app.config import get_settings

logger = logging.getLogger(__name__)


class EmailService:
    def __init__(self) -> None:
        self.settings = get_settings()

    def _from_domain(self) -> str:
        _, addr = parseaddr(self.settings.mail_from)
        if "@" in addr:
            return addr.split("@", 1)[1].strip().lower()
        return "friendinme.app"

    def _build_message(self, *, to_emails: list[str], subject: str, body: str) -> EmailMessage:
        msg = EmailMessage()
        msg["Subject"] = subject
        msg["From"] = self.settings.mail_from
        msg["To"] = ", ".join(to_emails)
        msg["Date"] = formatdate(localtime=True)
        msg["Message-ID"] = make_msgid(domain=self._from_domain())
        msg["MIME-Version"] = "1.0"
        # Ayuda a Gmail/Yahoo en correo transaccional
        unsub = self.settings.mail_from
        msg["List-Unsubscribe"] = f"<mailto:{unsub}?subject=unsubscribe>"
        msg.set_content(body)
        return msg

    def _send(self, msg: EmailMessage) -> None:
        use_ssl = self.settings.smtp_ssl or self.settings.smtp_port == 465
        context = ssl.create_default_context()
        if use_ssl:
            with smtplib.SMTP_SSL(
                self.settings.smtp_host, self.settings.smtp_port, context=context, timeout=30
            ) as smtp:
                if self.settings.smtp_user:
                    smtp.login(self.settings.smtp_user, self.settings.smtp_password)
                smtp.send_message(msg)
        elif self.settings.smtp_tls:
            with smtplib.SMTP(self.settings.smtp_host, self.settings.smtp_port, timeout=30) as smtp:
                smtp.ehlo()
                smtp.starttls(context=context)
                smtp.ehlo()
                if self.settings.smtp_user:
                    smtp.login(self.settings.smtp_user, self.settings.smtp_password)
                smtp.send_message(msg)
        else:
            with smtplib.SMTP(self.settings.smtp_host, self.settings.smtp_port, timeout=30) as smtp:
                if self.settings.smtp_user:
                    smtp.login(self.settings.smtp_user, self.settings.smtp_password)
                smtp.send_message(msg)

    def send_lead_notification(
        self,
        *,
        to_emails: list[str],
        subject: str,
        body: str,
    ) -> None:
        if not to_emails:
            return
        if not self.settings.smtp_host:
            logger.info("SMTP not configured; would email %s: %s", to_emails, body[:500])
            return

        msg = self._build_message(to_emails=to_emails, subject=subject, body=body)
        try:
            self._send(msg)
        except Exception as exc:  # noqa: BLE001
            logger.exception("Failed to send email: %s", exc)

    def send_adopter_results_link(self, *, to_email: str, results_url: str) -> bool:
        subject = "Tus resultados de compatibilidad — FriendInMe"
        body = (
            "Hola,\n\n"
            "Aquí tienes el enlace para ver tus matches de adopción en FriendInMe:\n\n"
            f"{results_url}\n\n"
            "Si no solicitaste este correo, puedes ignorarlo.\n\n"
            "— FriendInMe\n"
        )
        if not self.settings.smtp_host:
            logger.info("SMTP not configured; results link for %s: %s", to_email, results_url)
            return False
        self.send_lead_notification(to_emails=[to_email], subject=subject, body=body)
        return True

    def send_password_reset_link(self, *, to_email: str, reset_url: str, expires_minutes: int) -> bool:
        subject = "Restablecer contraseña del panel — FriendInMe"
        body = (
            "Hola,\n\n"
            "Has solicitado restablecer la contraseña de tu acceso al panel de FriendInMe.\n\n"
            f"Abre este enlace (válido {expires_minutes} minutos):\n"
            f"{reset_url}\n\n"
            "Si no pediste este cambio, puedes ignorar este correo; tu contraseña no se modificará.\n\n"
            "— FriendInMe\n"
            "https://friendinme.app\n"
        )
        if not self.settings.smtp_host:
            logger.info("SMTP not configured; password reset link for %s: %s", to_email, reset_url)
            return False
        msg = self._build_message(to_emails=[to_email], subject=subject, body=body)
        try:
            self._send(msg)
            return True
        except Exception as exc:  # noqa: BLE001
            logger.exception("Failed to send password reset email: %s", exc)
            return False

    def send_shelter_access_credentials(
        self,
        *,
        to_email: str,
        organization_name: str,
        contact_name: str,
        login_email: str,
        temporary_password: str,
        panel_login_url: str,
    ) -> bool:
        """Envía acceso al panel. Devuelve True si se intentó enviar con SMTP configurado sin error."""
        subject = f"Acceso al panel FriendInMe — {organization_name}"
        body = (
            f"Hola {contact_name},\n\n"
            f"Hemos aprobado el alta de «{organization_name}» en FriendInMe.\n\n"
            f"Ya puedes acceder al panel de refugio:\n"
            f"{panel_login_url}\n\n"
            f"Usuario (email): {login_email}\n"
            f"Contraseña temporal: {temporary_password}\n\n"
            f"Te recomendamos guardar esta contraseña en un lugar seguro y no compartirla. "
            f"Si la olvidas, contacta con el equipo FriendInMe para restablecerla.\n\n"
            f"Con el panel podrás publicar fichas de perros, gestionar fotos y atender solicitudes "
            f"de adoptantes.\n\n"
            f"Si no solicitaste este alta, responde a este correo o escribe a info@friendinme.app.\n\n"
            f"— Equipo FriendInMe\n"
            f"https://friendinme.app\n"
        )
        if not self.settings.smtp_host:
            logger.info(
                "SMTP not configured; shelter credentials for %s would be emailed to %s",
                organization_name,
                to_email,
            )
            return False
        msg = self._build_message(to_emails=[to_email], subject=subject, body=body)
        try:
            self._send(msg)
            return True
        except Exception as exc:  # noqa: BLE001
            logger.exception("Failed to send shelter credentials email: %s", exc)
            return False
