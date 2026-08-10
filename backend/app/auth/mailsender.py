"""Reusable mail sending helpers for auth flows."""

from __future__ import annotations

import os
import re
import smtplib
from email.mime.multipart import MIMEMultipart
from email.mime.text import MIMEText


class MailSenderError(RuntimeError):
    """Raised when sending email fails."""


def is_valid_email(email: str) -> bool:
    """Validate email format using regex."""
    pattern = r"^[\w\.-]+@[\w\.-]+\.\w+$"
    return re.match(pattern, email or "") is not None


def send_email(
    *,
    sender_email: str,
    app_password: str,
    recipient_email: str,
    subject: str,
    body: str,
    html: bool = False,
    smtp_host: str = "smtp.gmail.com",
    smtp_port: int = 465,
) -> None:
    """Send an email through SMTP over SSL."""
    if not is_valid_email(sender_email):
        raise ValueError("Invalid sender email format")
    if not is_valid_email(recipient_email):
        raise ValueError("Invalid recipient email format")
    if not app_password:
        raise ValueError("App password is required")

    msg = MIMEMultipart("alternative")
    msg["From"] = sender_email
    msg["To"] = recipient_email
    msg["Subject"] = subject
    msg.attach(MIMEText(body, "html" if html else "plain"))

    try:
        with smtplib.SMTP_SSL(smtp_host, smtp_port) as server:
            server.login(sender_email, app_password)
            server.sendmail(sender_email, recipient_email, msg.as_string())
    except smtplib.SMTPAuthenticationError as exc:
        raise MailSenderError("SMTP authentication failed") from exc
    except smtplib.SMTPConnectError as exc:
        raise MailSenderError("Unable to connect to SMTP server") from exc
    except Exception as exc:
        raise MailSenderError(f"Failed to send email: {exc}") from exc

def send_otp_email(recipient_email: str, otp_code: str, ttl_seconds: int = 300) -> None:
    """Send OTP email using sender credentials from environment variables."""
    sender_email = os.getenv("OTP_SENDER_EMAIL", "").strip()
    app_password = os.getenv("OTP_SENDER_APP_PASSWORD", "").strip()

    if not sender_email or not app_password:
        raise MailSenderError(
            "Missing OTP sender credentials. Set OTP_SENDER_EMAIL and OTP_SENDER_APP_PASSWORD."
        )

    ttl_minutes = max(1, ttl_seconds // 60)
    subject = "Your OTP verification code"
    body = (
        "Hello,\n\n"
        f"Your OTP code is: {otp_code}\n"
        f"This code will expire in {ttl_minutes} minute(s).\n\n"
        "If you did not request this code, please ignore this email."
    )

    send_email(
        sender_email=sender_email,
        app_password=app_password,
        recipient_email=recipient_email,
        subject=subject,
        body=body,
        html=False,
    )
