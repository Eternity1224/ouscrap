import smtplib
from email.message import EmailMessage

from app.config import settings
from app.utils.logging import logger


def send_email(to: str, subject: str, body: str) -> bool:
    """Envoie un e-mail si SMTP est configure, sinon journalise le contenu (mode local)."""
    if not settings.SMTP_HOST:
        logger.info("SMTP non configure - message pour %s : %s\n%s", to, subject, body)
        return False
    message = EmailMessage()
    message["From"] = settings.SMTP_FROM
    message["To"] = to
    message["Subject"] = subject
    message.set_content(body)
    try:
        with smtplib.SMTP(settings.SMTP_HOST, settings.SMTP_PORT, timeout=15) as smtp:
            if settings.SMTP_STARTTLS:
                smtp.starttls()
            if settings.SMTP_USER:
                smtp.login(settings.SMTP_USER, settings.SMTP_PASSWORD)
            smtp.send_message(message)
        return True
    except Exception:
        logger.exception("Echec d'envoi de l'e-mail a %s", to)
        return False
