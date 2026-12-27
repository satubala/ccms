"""Locate the OAuth Desktop client configuration bundled with CCMS."""
from __future__ import annotations

import os
import sys
from pathlib import Path


def oauth_client_file() -> Path:
    """Prefer the installer-bundled public desktop client configuration."""
    bundled = Path(getattr(sys, "_MEIPASS", Path(__file__).resolve().parent)) / "build_config" / "google_oauth_client.json"
    if bundled.is_file():
        return bundled
    return Path(os.getenv("APPDATA", str(Path.home()))) / "CCMS" / "google_oauth_client.json"
