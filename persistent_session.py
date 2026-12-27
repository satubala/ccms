"""Persistent Google Admin session protected by Windows DPAPI (current user).

Only the verified Google OIDC subject and email are persisted. OAuth tokens and
Google passwords are never stored here. The session has no time-based expiry and
is removed only by explicit logout or when its bound Google subject no longer
matches the local CCMS administrator.
"""
from __future__ import annotations

import ctypes
import json
import os
from pathlib import Path
from ctypes import wintypes

APP_DIR = Path(os.getenv("APPDATA", str(Path.home()))) / "CCMS"
SESSION_FILE = APP_DIR / "google_admin_session.bin"
_ENTROPY = b"CCMS Google Admin session v1"
_CRYPTPROTECT_UI_FORBIDDEN = 0x1


class _DATA_BLOB(ctypes.Structure):
    _fields_ = [("cbData", wintypes.DWORD), ("pbData", ctypes.POINTER(ctypes.c_byte))]


def _dpapi(data: bytes, *, decrypt: bool) -> bytes:
    if os.name != "nt":
        raise OSError("Persistent Google sessions require Windows DPAPI.")
    source = ctypes.create_string_buffer(data)
    entropy = ctypes.create_string_buffer(_ENTROPY)
    source_blob = _DATA_BLOB(len(data), ctypes.cast(source, ctypes.POINTER(ctypes.c_byte)))
    entropy_blob = _DATA_BLOB(len(_ENTROPY), ctypes.cast(entropy, ctypes.POINTER(ctypes.c_byte)))
    output_blob = _DATA_BLOB()
    crypt = ctypes.windll.crypt32
    if decrypt:
        ok = crypt.CryptUnprotectData(
            ctypes.byref(source_blob), None, ctypes.byref(entropy_blob), None, None,
            _CRYPTPROTECT_UI_FORBIDDEN, ctypes.byref(output_blob)
        )
    else:
        ok = crypt.CryptProtectData(
            ctypes.byref(source_blob), ctypes.c_wchar_p("CCMS Google Admin session"),
            ctypes.byref(entropy_blob), None, None, _CRYPTPROTECT_UI_FORBIDDEN,
            ctypes.byref(output_blob)
        )
    if not ok:
        raise ctypes.WinError()
    try:
        return ctypes.string_at(output_blob.pbData, output_blob.cbData)
    finally:
        ctypes.windll.kernel32.LocalFree(output_blob.pbData)


def save_session(sub: str, email: str) -> None:
    if not sub or not email:
        raise ValueError("A verified Google subject and email are required.")
    payload = json.dumps(
        {"version": 1, "sub": sub, "email": email},
        separators=(",", ":"), ensure_ascii=False
    ).encode("utf-8")
    encrypted = _dpapi(payload, decrypt=False)
    APP_DIR.mkdir(parents=True, exist_ok=True)
    temp = SESSION_FILE.with_suffix(".tmp")
    temp.write_bytes(encrypted)
    try:
        os.replace(temp, SESSION_FILE)
    finally:
        temp.unlink(missing_ok=True)


def load_session() -> dict[str, str] | None:
    if not SESSION_FILE.is_file():
        return None
    try:
        payload = json.loads(_dpapi(SESSION_FILE.read_bytes(), decrypt=True).decode("utf-8"))
        if payload.get("version") != 1 or not payload.get("sub") or not payload.get("email"):
            raise ValueError("Invalid session payload")
        return {"sub": str(payload["sub"]), "email": str(payload["email"])}
    except Exception:
        clear_session()
        return None


def clear_session() -> None:
    SESSION_FILE.unlink(missing_ok=True)
