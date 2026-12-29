"""Google Drive backup/restore for CCMS.

Backups are ordinary ZIP archives stored in the user's Google Drive. Google Drive
provides transport encryption and server-side encryption at rest; this module does
not provide client-side encryption because the product requirement is passwordless
restore from the same Google account on a replacement PC.
"""
from __future__ import annotations

import io
import json
import os
import shutil
import sqlite3
import tempfile
import zipfile
from datetime import datetime, timezone
from pathlib import Path

from google.auth.transport.requests import Request
from google.oauth2.credentials import Credentials
from google_auth_oauthlib.flow import InstalledAppFlow
from googleapiclient.discovery import build
from googleapiclient.http import MediaIoBaseUpload, MediaIoBaseDownload

from google_oauth_config import oauth_client_file

SCOPES = [
    "openid",
    "https://www.googleapis.com/auth/drive.file",
    "https://www.googleapis.com/auth/userinfo.email",
]
BACKUP_FOLDER_NAME = "CCMS_Backup"
BACKUP_FILE_NAME = "CCMS_Full_Backup.zip"
MAX_MEMBER_SIZE = 500 * 1024 * 1024


def _app_dir() -> Path:
    return Path(os.getenv("APPDATA", str(Path.home()))) / "CCMS"


def _oauth_client_file() -> Path:
    # Use the same public Desktop OAuth client config as Google sign-in.
    return oauth_client_file()


def _token_file() -> Path:
    return _app_dir() / "google_drive_token.json"


def _load_credentials(interactive: bool = False) -> Credentials:
    token_path = _token_file()
    credentials = None
    if token_path.exists():
        credentials = Credentials.from_authorized_user_file(str(token_path), SCOPES)
    if credentials and credentials.expired and credentials.refresh_token:
        credentials.refresh(Request())
        token_path.write_text(credentials.to_json(), encoding="utf-8")
    if credentials and credentials.valid:
        return credentials
    if not interactive:
        raise RuntimeError("Google Drive is not connected. Connect the Google account first.")
    client_file = _oauth_client_file()
    if not client_file.exists():
        raise FileNotFoundError(
            "Google OAuth Desktop client file is missing. Add google_oauth_client.json "
            "to %APPDATA%\\CCMS (or package it with CCMS)."
        )
    flow = InstalledAppFlow.from_client_secrets_file(str(client_file), SCOPES)
    credentials = flow.run_local_server(port=0, open_browser=True, prompt="consent")
    token_path.parent.mkdir(parents=True, exist_ok=True)
    token_path.write_text(credentials.to_json(), encoding="utf-8")
    try:
        os.chmod(token_path, 0o600)
    except OSError:
        pass
    return credentials


def _service(interactive: bool = False):
    credentials = _load_credentials(interactive)
    return build("drive", "v3", credentials=credentials, cache_discovery=False)


def connect_google_drive() -> str:
    service = _service(interactive=True)
    profile = build("oauth2", "v2", credentials=_load_credentials(interactive=False), cache_discovery=False).userinfo().get().execute()
    email = profile.get("email", "")
    if not email:
        raise RuntimeError("Google did not return the connected account email.")
    return email


def connected_email() -> str:
    service = _service(interactive=False)
    profile = build("oauth2", "v2", credentials=_load_credentials(interactive=False), cache_discovery=False).userinfo().get().execute()
    return profile.get("email", "")


def has_saved_credentials() -> bool:
    return _token_file().exists()


def disconnect_google_drive() -> None:
    try:
        _token_file().unlink(missing_ok=True)
    except OSError:
        pass


def _folder_id(service) -> str:
    safe_name = BACKUP_FOLDER_NAME.replace("'", "\\'")
    result = service.files().list(
        q=f"name = '{safe_name}' and mimeType = 'application/vnd.google-apps.folder' and trashed = false",
        spaces="drive",
        fields="files(id,name)",
        pageSize=20,
    ).execute()
    folders = result.get("files", [])
    if folders:
        return folders[0]["id"]
    created = service.files().create(
        body={"name": BACKUP_FOLDER_NAME, "mimeType": "application/vnd.google-apps.folder"},
        fields="id",
    ).execute()
    return created["id"]


def _backup_file_id(service, folder_id: str):
    safe_name = BACKUP_FILE_NAME.replace("'", "\\'")
    result = service.files().list(
        q=f"name = '{safe_name}' and '{folder_id}' in parents and trashed = false",
        spaces="drive",
        fields="files(id,name,modifiedTime,size)",
        orderBy="modifiedTime desc",
        pageSize=10,
    ).execute()
    files = result.get("files", [])
    return files[0]["id"] if files else None


def _make_archive(db_path: Path, photo_dir: Path, archive_path: Path, receipt_dir: Path | None = None) -> None:
    db_path = Path(db_path)
    if not db_path.exists():
        raise FileNotFoundError(f"CCMS database not found: {db_path}")
    archive_path.parent.mkdir(parents=True, exist_ok=True)
    fd, snapshot_name = tempfile.mkstemp(prefix="ccms_snapshot_", suffix=".db", dir=str(archive_path.parent))
    os.close(fd)
    snapshot = Path(snapshot_name)
    try:
        source = sqlite3.connect(str(db_path), timeout=30)
        target = sqlite3.connect(str(snapshot))
        try:
            source.backup(target)
            result = target.execute("PRAGMA quick_check").fetchone()[0]
            if result != "ok":
                raise sqlite3.DatabaseError(f"Database snapshot failed integrity check: {result}")
        finally:
            target.close()
            source.close()
        manifest = {
            "app": "CCMS",
            "format": 1,
            "created_at": datetime.now(timezone.utc).isoformat(),
            "database": "database/ccms.db",
            "photos_directory": "student_photos/",
            "receipts_directory": "receipts/",
        }
        with zipfile.ZipFile(archive_path, "w", zipfile.ZIP_DEFLATED) as archive:
            archive.write(snapshot, "database/ccms.db")
            archive.writestr("manifest.json", json.dumps(manifest, indent=2))
            if photo_dir.exists():
                for file_path in photo_dir.rglob("*"):
                    if file_path.is_file():
                        archive.write(
                            file_path,
                            "student_photos/" + file_path.relative_to(photo_dir).as_posix(),
                        )
            if receipt_dir is not None and Path(receipt_dir).exists():
                receipt_dir = Path(receipt_dir)
                for file_path in receipt_dir.rglob("*"):
                    if file_path.is_file():
                        archive.write(file_path, "receipts/" + file_path.relative_to(receipt_dir).as_posix())
    finally:
        snapshot.unlink(missing_ok=True)


def upload_latest_backup(db_path: Path, photo_dir: Path, receipt_dir: Path | None = None) -> dict:
    service = _service(interactive=False)
    folder_id = _folder_id(service)
    with tempfile.TemporaryDirectory(prefix="ccms_cloud_backup_") as tmp_dir:
        archive_path = Path(tmp_dir) / BACKUP_FILE_NAME
        _make_archive(Path(db_path), Path(photo_dir), archive_path, receipt_dir)
        existing_id = _backup_file_id(service, folder_id)
        # Upload from an in-memory stream rather than a file handle. The
        # Google API resumable uploader can retain its stream between chunks;
        # on Windows that can keep the temporary ZIP locked during cleanup.
        # Releasing the stream before TemporaryDirectory exits avoids WinError 32.
        archive_stream = io.BytesIO(archive_path.read_bytes())
        try:
            media = MediaIoBaseUpload(
                archive_stream,
                mimetype="application/zip",
                chunksize=1024 * 1024,
                resumable=True,
            )
            if existing_id:
                result = service.files().update(
                    fileId=existing_id,
                    media_body=media,
                    fields="id,name,modifiedTime,size",
                ).execute()
            else:
                result = service.files().create(
                    body={"name": BACKUP_FILE_NAME, "parents": [folder_id]},
                    media_body=media,
                    fields="id,name,modifiedTime,size",
                ).execute()
        finally:
            archive_stream.close()
    return result


def download_latest_backup() -> Path:
    service = _service(interactive=True)
    folder_id = _folder_id(service)
    file_id = _backup_file_id(service, folder_id)
    if not file_id:
        raise FileNotFoundError("No CCMS backup was found in this Google Drive account.")
    _app_dir().mkdir(parents=True, exist_ok=True)
    fd, name = tempfile.mkstemp(prefix="ccms_drive_restore_", suffix=".zip", dir=str(_app_dir()))
    os.close(fd)
    target = Path(name)
    request = service.files().get_media(fileId=file_id)
    with open(target, "wb") as output:
        downloader = MediaIoBaseDownload(output, request, chunksize=1024 * 1024)
        done = False
        while not done:
            _, done = downloader.next_chunk()
    return target


def restore_backup_archive(
    archive_path: Path,
    db_path: Path,
    photo_dir: Path,
    verify_database_file,
    receipt_dir: Path | None = None,
) -> None:
    """Validate a Drive backup fully before replacing local database/photos/receipts."""
    archive_path = Path(archive_path)
    db_path = Path(db_path)
    photo_dir = Path(photo_dir)
    app_dir = db_path.parent
    stage = app_dir / "cloud_restore_staging"
    staged_db = stage / "database" / "ccms.db"
    staged_photos = stage / "student_photos"
    staged_receipts = stage / "receipts"
    stage.mkdir(parents=True, exist_ok=True)
    staged_db.parent.mkdir(parents=True, exist_ok=True)
    staged_photos.mkdir(parents=True, exist_ok=True)
    staged_receipts.mkdir(parents=True, exist_ok=True)
    try:
        with zipfile.ZipFile(archive_path, "r") as archive:
            names = set(archive.namelist())
            has_receipts = any(name.startswith("receipts/") for name in names)
            if "database/ccms.db" not in names or "manifest.json" not in names:
                raise ValueError("The Drive backup is missing its database or manifest.")
            manifest = json.loads(archive.read("manifest.json").decode("utf-8"))
            if manifest.get("app") != "CCMS" or manifest.get("format") != 1:
                raise ValueError("This backup format is not supported by this CCMS version.")
            for member in archive.infolist():
                rel = Path(member.filename)
                win_rel = __import__("pathlib").PureWindowsPath(member.filename)
                if rel.is_absolute() or win_rel.is_absolute() or win_rel.drive or ".." in rel.parts or ".." in win_rel.parts:
                    raise ValueError("The backup contains an unsafe file path.")
                if member.file_size > MAX_MEMBER_SIZE:
                    raise ValueError("A backup file exceeds the 500 MB safety limit.")
            archive.extract("database/ccms.db", stage)
            for member in archive.infolist():
                if member.filename.startswith("student_photos/") and not member.is_dir():
                    archive.extract(member, stage)
                elif member.filename.startswith("receipts/") and not member.is_dir():
                    archive.extract(member, stage)
        if verify_database_file(staged_db) != "ok":
            raise ValueError("The downloaded database failed its integrity check.")

        safety_db = app_dir / f"pre_cloud_restore_{datetime.now():%Y%m%d_%H%M%S}.db"
        if db_path.exists():
            source = sqlite3.connect(str(db_path), timeout=30)
            target = sqlite3.connect(str(safety_db))
            try:
                source.backup(target)
            finally:
                target.close()
                source.close()

        staged_live = app_dir / "ccms_cloud_restore_new.db"
        shutil.copy2(staged_db, staged_live)
        # Caller must ensure no application DB connection is open before this replace.
        for suffix in ("-wal", "-shm"):
            sidecar = Path(str(db_path) + suffix)
            if sidecar.exists():
                sidecar.unlink()
        os.replace(staged_live, db_path)

        if staged_photos.exists():
            old_photos = app_dir / f"student_photos_pre_cloud_restore_{datetime.now():%Y%m%d_%H%M%S}"
            if photo_dir.exists():
                os.replace(photo_dir, old_photos)
            os.replace(staged_photos, photo_dir)
        if receipt_dir is not None and has_receipts:
            receipt_dir = Path(receipt_dir)
            old_receipts = app_dir / ("receipts_pre_cloud_restore_" + datetime.now().strftime("%Y%m%d_%H%M%S"))
            if receipt_dir.exists():
                os.replace(receipt_dir, old_receipts)
            os.replace(staged_receipts, receipt_dir)
    finally:
        shutil.rmtree(stage, ignore_errors=True)
