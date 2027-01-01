"""Transactional email delivery.

SMTP failures are logged and reported via the return value instead of
raising, so a broken mail provider never crashes auth workflows.
"""

import logging
import smtplib
from email.message import EmailMessage

from app.core.config import settings

logger = logging.getLogger(__name__)


def send_email(to_email: str, subject: str, body: str) -> bool:
    """Send a plain-text email. Returns True on success, False otherwise."""
    if not settings.smtp_host or not settings.smtp_from_email:
        logger.warning("SMTP is not configured; skipping email to %s", to_email)
        return False
    message = EmailMessage()
    message["Subject"] = subject
    message["From"] = settings.smtp_from_email
    message["To"] = to_email
    message.set_content(body)
    try:
        with smtplib.SMTP(settings.smtp_host, settings.smtp_port, timeout=15) as server:
            if settings.smtp_starttls:
                server.starttls()
            if settings.smtp_username:
                server.login(settings.smtp_username, settings.smtp_password or "")
            server.send_message(message)
    except (OSError, smtplib.SMTPException):
        logger.exception("Failed to send email to %s", to_email)
        return False
    return True
