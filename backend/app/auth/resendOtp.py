"""OTP helpers for auth flows."""

from __future__ import annotations

import hmac
import secrets
from datetime import datetime, timedelta, timezone

from app.auth.mailsender import send_otp_email


def generate_otp(length: int = 6) -> str:
    """Generate a numeric OTP string with the requested length."""
    if length <= 0:
        raise ValueError("OTP length must be greater than 0")

    max_value = 10**length
    return f"{secrets.randbelow(max_value):0{length}d}"


def get_otp_expires_at(ttl_seconds: int = 300) -> datetime:
    """Return OTP expiration timestamp in UTC."""
    if ttl_seconds <= 0:
        raise ValueError("OTP ttl_seconds must be greater than 0")
    return datetime.now(timezone.utc) + timedelta(seconds=ttl_seconds)


def verify_otp(input_otp: str, expected_otp: str, expires_at: datetime) -> bool:
    """Verify OTP value and expiration time."""
    if not input_otp or not expected_otp:
        return False

    if expires_at.tzinfo is None:
        expires_at = expires_at.replace(tzinfo=timezone.utc)

    now = datetime.now(timezone.utc)
    if now > expires_at:
        return False

    # compare_digest prevents timing leaks for string comparison.
    return hmac.compare_digest(input_otp.strip(), expected_otp.strip())


def generate_and_send_otp(recipient_email: str, ttl_seconds: int = 300) -> tuple[str, datetime]:
    """Generate OTP, send it to email, and return (otp, expires_at)."""
    otp_code = generate_otp()
    expires_at = get_otp_expires_at(ttl_seconds=ttl_seconds)
    send_otp_email(recipient_email=recipient_email, otp_code=otp_code, ttl_seconds=ttl_seconds)
    return otp_code, expires_at
