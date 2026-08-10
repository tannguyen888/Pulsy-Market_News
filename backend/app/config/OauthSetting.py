"""Google OAuth/Gmail settings and helper functions."""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any

import google.auth.exceptions
from google.auth.transport.requests import Request as GoogleRequest
from google.oauth2 import id_token
from google.oauth2.credentials import Credentials
from googleapiclient.discovery import Resource, build
from google_auth_oauthlib.flow import InstalledAppFlow

from app.core.settings import settings


def _build_client_config() -> dict[str, Any]:
    if not settings.google_client_id or not settings.google_client_secret:
        raise ValueError("GOOGLE_CLIENT_ID and GOOGLE_CLIENT_SECRET must be configured")

    return {
        "installed": {
            "client_id": settings.google_client_id,
            "client_secret": settings.google_client_secret,
            "auth_uri": "https://accounts.google.com/o/oauth2/auth",
            "token_uri": "https://oauth2.googleapis.com/token",
            "redirect_uris": ["http://localhost"],
        }
    }


def _load_credentials(token_file: Path) -> Credentials | None:
    if not token_file.exists():
        return None

    with token_file.open("r", encoding="utf-8") as f:
        creds_data = json.load(f)
    return Credentials.from_authorized_user_info(creds_data, settings.google_scopes_list)


def _refresh_or_authorize(creds: Credentials | None, token_file: Path) -> Credentials:
    if creds and creds.valid:
        return creds

    client_config = _build_client_config()
    flow = InstalledAppFlow.from_client_config(client_config, settings.google_scopes_list)
    creds = flow.run_local_server(port=settings.google_oauth_local_server_port)

    token_file.parent.mkdir(parents=True, exist_ok=True)
    with token_file.open("w", encoding="utf-8") as f:
        f.write(creds.to_json())
    return creds


def get_gmail_service(token_file_path: str | None = None) -> Resource:
  
    token_path = Path(token_file_path or settings.google_token_file)

    try:
        creds = _load_credentials(token_path)
        creds = _refresh_or_authorize(creds, token_path)
        return build("gmail", "v1", credentials=creds)
    except google.auth.exceptions.GoogleAuthError as exc:
        raise RuntimeError(f"Google authentication failed: {exc}") from exc


def verify_google_id_token(token: str) -> dict[str, Any]:
    """Verify Google ID token and return payload claims."""
    if not settings.google_client_id:
        raise ValueError("GOOGLE_CLIENT_ID must be configured for OAuth login")

    try:
        payload = id_token.verify_oauth2_token(token, GoogleRequest(), settings.google_client_id)
    except Exception as exc:  # pragma: no cover - Google lib raises multiple token errors
        raise ValueError("Invalid Google ID token") from exc

    issuer = payload.get("iss")
    if issuer not in {"accounts.google.com", "https://accounts.google.com"}:
        raise ValueError("Invalid Google token issuer")

    return payload
