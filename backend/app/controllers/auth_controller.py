"""Auth API controller layer."""

from datetime import datetime, timedelta, timezone
from threading import Lock

from fastapi import APIRouter, Depends, HTTPException, Request, status
from sqlalchemy.orm import Session

from app.config.OauthSetting import verify_google_id_token
from app.config.createToken import create_access_token, get_current_token_payload
from app.core.database import get_db
from app.core.settings import settings
from app.repositories.user_repository import UserRepository
from app.schemas.auth_schema import OAuthLoginRequest, TokenPayloadResponse, TokenRequest, TokenResponse

router = APIRouter(prefix="/auth", tags=["auth"])

_attempt_lock = Lock()
_failed_attempts: dict[str, list[datetime]] = {}
_locked_until: dict[str, datetime] = {}


def _identity_key(item: TokenRequest, request: Request) -> str:
    identity = (item.email or item.user_id or "anonymous").strip().lower()
    client_ip = request.client.host if request.client else "unknown"
    return f"{identity}|{client_ip}"


def _is_locked(key: str, now: datetime) -> tuple[bool, int]:
    lock_expires_at = _locked_until.get(key)
    if not lock_expires_at:
        return False, 0

    if lock_expires_at > now:
        remaining_seconds = int((lock_expires_at - now).total_seconds())
        return True, max(1, remaining_seconds)

    _locked_until.pop(key, None)
    return False, 0


def _record_failure(key: str, now: datetime) -> None:
    attempts = _failed_attempts.setdefault(key, [])
    window_start = now - timedelta(seconds=settings.login_attempts_window_seconds)
    attempts[:] = [attempt for attempt in attempts if attempt >= window_start]
    attempts.append(now)

    if len(attempts) >= settings.login_attempts_limit:
        _locked_until[key] = now + timedelta(seconds=settings.login_attempts_lockout_time_seconds)
        _failed_attempts.pop(key, None)


def _clear_failures(key: str) -> None:
    _failed_attempts.pop(key, None)
    _locked_until.pop(key, None)


@router.post("/token", response_model=TokenResponse)
def create_token(item: TokenRequest, request: Request, db: Session = Depends(get_db)):
    repo = UserRepository(db)
    now = datetime.now(timezone.utc)
    key = _identity_key(item, request)

    with _attempt_lock:
        locked, remaining_seconds = _is_locked(key, now)
        if locked:
            raise HTTPException(
                status_code=status.HTTP_429_TOO_MANY_REQUESTS,
                detail=f"Too many failed login attempts. Try again in {remaining_seconds} seconds.",
            )

    user = repo.get_by_id(item.user_id) if item.user_id else repo.get_by_email(item.email or "")
    if not user:
        with _attempt_lock:
            _record_failure(key, now)
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid credentials")

    with _attempt_lock:
        _clear_failures(key)

    token = create_access_token(
        {
            "sub": user.id,
            "email": user.email,
            "role": user.role,
        }
    )

    return TokenResponse(
        access_token=token,
        expires_in=settings.jwt_access_token_expire_minutes * 60,
    )


@router.get("/me", response_model=TokenPayloadResponse)
def get_me(payload: dict = Depends(get_current_token_payload)):
    return TokenPayloadResponse(
        sub=str(payload.get("sub", "")),
        email=str(payload.get("email", "")),
        role=str(payload.get("role", "")),
        exp=int(payload.get("exp", 0)),
        iat=int(payload.get("iat", 0)),
    )



@router.get("/health", response_model=dict)
def health_check():
    return {"status": "ok"}

@router.get("/version", response_model=dict)
def version_check():
    return {"version": settings.app_version}

@router.post("/oauth/login", response_model=TokenResponse)
def oauth_login(item: OAuthLoginRequest, db: Session = Depends(get_db)):
    repo = UserRepository(db)
    try:
        oauth_payload = verify_google_id_token(item.id_token)
    except ValueError as exc:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail=str(exc)) from exc

    email = str(oauth_payload.get("email", "")).strip().lower()
    email_verified = bool(oauth_payload.get("email_verified", False))
    if not email or not email_verified:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Unverified Google account")

    user = repo.get_by_email(email)
    if not user:
        full_name = str(oauth_payload.get("name") or email.split("@")[0])
        user_payload = {
            "email": email,
            "full_name": full_name,
            "role": "user",
        }
        user = repo.create(user_payload)

    token = create_access_token(
        {
            "sub": user.id,
            "email": user.email,
            "role": user.role,
        }
    )

    return TokenResponse(
        access_token=token,
        expires_in=settings.jwt_access_token_expire_minutes * 60,
    )
    
    
@router.post("/send-otp", response_model=dict)
def send_otp_email_endpoint(recipient_email: str, ttl_seconds: int = 300):
    try:
        from app.auth.resendOtp import generate_and_send_otp
        otp_code, expires_at = generate_and_send_otp(recipient_email=recipient_email, ttl_seconds=ttl_seconds)
        return {"otp": otp_code, "expires_at": expires_at.isoformat()}
    except Exception as exc:
        raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail=str(exc)) from exc
    