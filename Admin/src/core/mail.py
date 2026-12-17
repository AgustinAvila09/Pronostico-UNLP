"""Envío de correos por SMTP (MailHog en desarrollo, SMTP de la Facultad en producción)."""
import os
import smtplib
from email.message import EmailMessage


def send_mail(to, subject, body):
    """Envía un mail de texto plano. Lanza una excepción si el envío falla."""
    msg = EmailMessage()
    msg["From"] = os.getenv("MAIL_FROM", "no-reply@fcaglp.unlp.edu.ar")
    msg["To"] = to
    msg["Subject"] = subject
    msg.set_content(body)

    host = os.getenv("MAIL_SERVER", "localhost")
    port = int(os.getenv("MAIL_PORT", "1025"))
    with smtplib.SMTP(host, port, timeout=10) as smtp:
        if os.getenv("MAIL_USE_TLS", "false").lower() == "true":
            smtp.starttls()
        user = os.getenv("MAIL_USERNAME")
        if user:
            smtp.login(user, os.getenv("MAIL_PASSWORD", ""))
        smtp.send_message(msg)
