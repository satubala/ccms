# CCMS — Coaching Center Management Software

[![Latest release](https://img.shields.io/github/v/release/satubala/ccms?display_name=tag)](https://github.com/satubala/ccms/releases/latest)
[![License: MIT](https://img.shields.io/badge/License-MIT-blue.svg)](LICENSE)

**CCMS** is an offline-first Windows desktop application for coaching-centre administration. It is built with Python and PySide6 and stores operational data locally in SQLite.

| Detail | Information |
| --- | --- |
| Current stable release | [v5.1.1](https://github.com/satubala/ccms/releases/tag/v5.1.1) |
| Platform | Windows 10/11 (64-bit) |
| Technology | Python 3.13, PySide6, SQLite |
| Application type | Offline-first desktop software |
| License | MIT |

## Download and install

Download the latest installer from the [official GitHub Releases page](https://github.com/satubala/ccms/releases/latest).

1. Open the latest release.
2. Download `CCMS_Setup.exe` from **Assets**.
3. Run the installer and follow the prompts.
4. Launch CCMS.

Only download installers from this repository's Releases page. Before upgrading, create a backup from inside the application and keep a separate copy. Do not delete the application-data folder during an update.

## Features

- Student records and student-photo management
- Attendance management
- Fee collection, payment records, outstanding balances and receipts
- Dashboard, transaction history and recycle-bin workflows
- CSV, Excel and PDF export
- WhatsApp payment-message sharing through the system browser
- SQLite backup and restore, including a pre-restore safety copy and integrity checks
- Google-only administrator sign-in using verified Google OpenID Connect identity
- Persistent administrator session across restarts and temporary internet outages
- Optional Google Drive backup of the local database and student photos, with queued retry after connectivity returns
- Light, dark and system themes
- Rotating diagnostic logs and schema migration ledger
- Read-only System Health panel for database integrity, foreign-key checks, migration history, disk space, latest backup time and record counts

**Cloud backup is backup/restore, not live multi-computer synchronization.** Each computer maintains its own local working database. A Drive backup can be restored on a replacement computer.

## Administrator sign-in and offline use

- The first administrator sign-in requires an internet connection and a Google account.
- After successful sign-in, CCMS stores the verified Google subject ID and email in a Windows DPAPI-protected local session.
- The session survives application restarts and temporary internet outages. It does not expire automatically.
- Use **Logout** inside CCMS to clear the local session. The next launch then requires an online Google sign-in.
- The local session does not store the Google password or Google OAuth access/refresh tokens.
- The session is tied to the current Windows user profile. Anyone who can use that same unlocked Windows account may be able to open CCMS; log out on shared computers.

## Google Drive backup setup

Google Drive backup is configured separately from administrator sign-in.

1. Sign in to CCMS with the authorized Google administrator account.
2. Open **Settings → Backup** (Backup Settings).
3. Connect and authorize the Google Drive account using the configured Google Desktop OAuth client.
4. Confirm the connected Drive account shown in the settings.

Meaningful local data changes are queued for backup. When Drive is connected and the internet is available, CCMS uploads the backup. If the computer is offline or an upload fails, the pending backup remains queued and is retried while the application is running and Drive is connected. A startup backup attempt is also made.

**Security note:** Drive backups are not client-side encrypted. Anyone with access to the connected Drive account may be able to read the backup contents. Protect the Google account and Windows user account accordingly.

### Google OAuth configuration

The Google Desktop OAuth client JSON is expected at:

```text
%APPDATA%\\CCMS\\google_oauth_client.json
```

Administrator sign-in and Drive backup use separate authorization scopes. Keep the OAuth client configuration private and do not commit it to the repository.

## Data location and backup safety

CCMS stores local application data under:

```text
%APPDATA%\\CCMS
```

This folder contains the SQLite database, backups, logs, student photos and the protected local administrator-session file.

- Create a complete in-app backup before upgrading or moving to another computer.
- Keep a separate copy of important backups.
- Do not delete the application-data folder when updating the program.
- Never commit real databases, backups, logs, OAuth client files, session files or student photos to GitHub.
- Use synthetic data for development and tests.

## Run from source

### Requirements

- Windows 10/11, 64-bit
- Python 3.13 x64
- Dependencies listed in `requirements.txt`

### Setup

Open PowerShell in the project folder:

```powershell
py -3.13 -m venv .venv
.venv\\Scripts\\Activate.ps1
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
python main.py
```

Alternatively, run `run_windows.bat` on Windows.

## Build the Windows installer

1. Run `build_exe.bat` to create the PyInstaller application folder.
2. Install Inno Setup 6 or 7.
3. Run `build_setup.bat` to create `installer_output/CCMS_Setup.exe`.

Build scripts may download packages from PyPI. Review dependencies and build output before distributing an installer. The repository source does not contain the prebuilt installer; download it from Releases.

## Privacy, security and operational notes

The database may contain personal information, student photographs, guardian contact details and payment records. Restrict access to the Windows account and Google Drive account that hold this information.

The application has not undergone an independent security audit. Test upgrades, backup and restore procedures on copies of data before using them in production. The System Health panel is diagnostic and does not automatically repair data.

## Testing

Automated checks cover selected source, release-sanity, session and backup workflows. They do not replace testing on the target Windows computers. Before production use, verify GUI workflows, printing, WhatsApp handoff, installer upgrades and real backup/restore scenarios with a safe test database.

## Documentation

- [বাংলা README](README_BN.md)
- [Changelog](CHANGELOG.md)
- [Contributing guide](CONTRIBUTING.md)
- [Security policy](SECURITY.md)
- [Google Drive setup notes](docs/GOOGLE_DRIVE_SETUP.md)

## Contributing

Contributions are welcome. Read [CONTRIBUTING.md](CONTRIBUTING.md), use synthetic data in tests, and report security issues privately as described in [SECURITY.md](SECURITY.md).

## License

CCMS is distributed under the [MIT License](LICENSE).

---

**Maintainer/publisher metadata in the application:** Satu Kumar Bala.

For bugs, feature requests and improvements, [open an issue](https://github.com/satubala/ccms/issues).
