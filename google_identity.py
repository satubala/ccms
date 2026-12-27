"""Google OpenID Connect authentication for CCMS desktop admin sign-in.

This flow is deliberately separate from Google Drive backup authorization. It
requests no Drive scopes and persists no OAuth access/refresh tokens.
"""
from __future__ import annotations

import json
import os
import secrets
from pathlib import Path

from google.auth.transport.requests import Request
from google.oauth2 import id_token
from google_auth_oauthlib.flow import InstalledAppFlow

from google_oauth_config import oauth_client_file

SCOPES = [
    "openid",
    "https://www.googleapis.com/auth/userinfo.email",
    "https://www.googleapis.com/auth/userinfo.profile",
]


def _app_dir() -> Path:
    return Path(os.getenv("APPDATA", str(Path.home()))) / "CCMS"


def _client_file() -> Path:
    return oauth_client_file()


def authenticate_google_account() -> dict[str, str]:
    """Run OIDC Authorization Code + PKCE and return verified stable identity."""
    client_file = _client_file()
    if not client_file.is_file():
        raise FileNotFoundError(
            "Google OAuth Desktop client JSON পাওয়া যায়নি। "
            "%APPDATA%\\CCMS\\google_oauth_client.json ফাইলটি যোগ করুন।"
        )
    config = json.loads(client_file.read_text(encoding="utf-8"))
    client = config.get("installed") or config.get("web") or {}
    client_id = client.get("client_id")
    if not client_id:
        raise ValueError("Google OAuth client JSON-এ client_id নেই।")

    nonce = secrets.token_urlsafe(32)
    verifier = secrets.token_urlsafe(64)
    flow = InstalledAppFlow.from_client_secrets_file(
        str(client_file),
        scopes=SCOPES,
        code_verifier=verifier,
    )
    flow.run_local_server(
        host="localhost",
        port=0,
        open_browser=True,
        prompt="select_account",
        nonce=nonce,
        timeout_seconds=180,
    )
    raw_token = getattr(flow.credentials, "id_token", None)
    if not raw_token:
        raise PermissionError("Google ID token পাওয়া যায়নি; Sign-In বাতিল করা হয়েছে।")

    claims = id_token.verify_oauth2_token(raw_token, Request(), audience=client_id)
    if claims.get("nonce") != nonce:
        raise PermissionError("Google Sign-In nonce যাচাই ব্যর্থ হয়েছে।")
    if claims.get("iss") not in ("accounts.google.com", "https://accounts.google.com"):
        raise PermissionError("Google token issuer সঠিক নয়।")
    if claims.get("email_verified") is not True:
        raise PermissionError("Google account-এর email verified নয়।")

    subject = claims.get("sub")
    email = claims.get("email")
    if not subject or not email:
        raise PermissionError("Google account-এর প্রয়োজনীয় পরিচয় পাওয়া যায়নি।")
    return {"sub": str(subject), "email": str(email).strip().lower()}
