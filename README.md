# CCMS — Coaching Center Management Software

[![Latest release](https://img.shields.io/github/v/release/satubala/ccms?display_name=tag)](https://github.com/satubala/ccms/releases/latest)
[![License: MIT](https://img.shields.io/badge/License-MIT-blue.svg)](LICENSE)
[![Platform](https://img.shields.io/badge/platform-Windows%2010%2F11-blue)](#download-and-install)

**CCMS** is an offline-first desktop application for coaching-centre administration. It is built with Python, PySide6 and SQLite, with local data storage and optional Google Drive backup.

| Detail | Information |
| --- | --- |
| Current release | [v5.1.2](https://github.com/satubala/ccms/releases/tag/v5.1.2) |
| Platform | Windows 10/11 (64-bit) |
| Technology | Python 3.13, PySide6, SQLite |
| Application type | Offline-first desktop software |
| License | MIT |

## Download and install

**Latest stable version: v5.1.2**

[Download CCMS_Setup.exe](https://github.com/satubala/ccms/releases/download/v5.1.2/CCMS_Setup.exe) · [All releases](https://github.com/satubala/ccms/releases)

1. Download `CCMS_Setup.exe` from the official GitHub Releases page.
2. Run the installer and follow the setup instructions.
3. Launch CCMS.
4. Connect to the internet for the first Google administrator sign-in.

The official Windows installer includes the Google OAuth client configuration. End users do not need to create a Google Cloud project, download an OAuth JSON file, or copy OAuth configuration into AppData.

> Download installers only from this repository's Releases page. Before upgrading an existing installation, create and keep a separate backup of your application data.

## Screenshots

The following screenshots show the CCMS interface. They use the Bengali-language UI.

| Dashboard | Student management |
| --- | --- |
| ![CCMS dashboard](docs/dashboard.png) | ![Student management](docs/student-management.png) |

| Fee collection | Transactions and receipts |
| --- | --- |
| ![Fee collection](docs/fee-collection.png) | ![Transactions and receipts](docs/transaction-and-receipt.png) |

| Outstanding fees |
| --- |
| ![Outstanding fees](docs/due-fees-management.png) |

## Features

### Coaching-centre management
- Student records and student-photo management
- Attendance management
- Fee collection, payment history and outstanding-fee tracking
- Receipts and transaction records
- Dashboard and recycle-bin workflows
- WhatsApp payment-message sharing through the system browser
- CSV, Excel and PDF export features

### Local data and reliability
- Offline-first operation with a local SQLite database
- Local database backup and restore
- Pre-restore safety copy and database integrity checks
- Schema migration ledger
- Rotating diagnostic logs
- Read-only System Health panel showing database integrity, foreign-key checks, migration history, disk space, latest backup time and record counts
- Light, dark and system themes

### Google administrator sign-in
- Google OpenID Connect is the administrator sign-in method.
- The first sign-in requires an internet connection and verifies the Google identity.
- After successful sign-in, the verified local admin session persists across application restarts and temporary internet outages.
- The local session is protected with Windows DPAPI and stores the verified Google subject ID and email, not the Google password or OIDC access/refresh tokens.
- The session does not automatically expire. Use **Logout** to clear it; the next launch then requires an online Google sign-in.
- The session is tied to the current Windows user profile. On shared computers, sign out when finished.
- Existing databases created before Google sign-in require the previous Admin username/password once to verify ownership and link the Google identity. Legacy password and recovery hashes are removed after successful migration.

### Google Drive backup and restore
- Drive backup authorization is separate from administrator sign-in.
- Configure Google Drive in **Settings → Backup** and verify the connected account.
- CCMS queues a debounced full backup after meaningful local data changes.
- The backup includes the SQLite database and student photos in one archive.
- If the computer is offline or an upload fails, the pending backup is retained and retried while CCMS is running and Drive is connected.
- Restore the backup on a replacement PC using the same Google account.
- The official Windows installer bundles the OAuth client configuration; end users do not need to supply their own JSON file.

**Important backup limitations**
- Google Drive backup is backup/restore, not live synchronization between multiple PCs.
- Automatic upload requires internet access and runs while CCMS is open. Changes made after the last successful upload may be lost if the computer fails before the next upload completes.
- Backups are not client-side encrypted. Anyone with sufficient access to the connected Google Drive account or backup file may be able to read the contents.
- Google Drive token data is stored separately under `%APPDATA%\\CCMS`; treat the token file and the Google account as sensitive.

See [Google Drive backup and restore setup](docs/GOOGLE_DRIVE_SETUP.md) for maintainer configuration, backup behavior and security limitations.

## Run from source

### Requirements
- Windows 10/11, 64-bit
- Python 3.13 x64
- Dependencies listed in `requirements.txt`

### Setup

Open PowerShell in the project folder and run:

```powershell
py -3.13 -m venv .venv
.venv\\Scripts\\Activate.ps1
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
python main.py
```

Alternatively, on Windows, run `run_windows.bat`.

## Build the Windows installer

To build the application yourself:

1. Run `build_exe.bat` to create the PyInstaller application folder.
2. Install Inno Setup 6 or 7.
3. Run `build_setup.bat` to create `installer_output/CCMS_Setup.exe`.

The official release workflow prepares the bundled OAuth client configuration from the repository Actions secret `CCMS_GOOGLE_OAUTH_CLIENT_SECRET`, builds the PyInstaller application and creates the Windows installer. The desktop OAuth client configuration is necessarily present in the distributed desktop application; a desktop client secret must not be treated as a confidential server-side secret.

## Data location and backups

CCMS stores local application data under:

```text
%APPDATA%\\CCMS
```

This folder includes the SQLite database, backups, logs, student photos and local authentication/Drive state.

- Create a complete backup from within the application before upgrading.
- Keep a separate copy of important backups.
- Do not delete the application-data folder when updating the program.
- Do not share the Google Drive token file or backup archive.

## Privacy and security

The database and backup archive may contain personally identifiable information, student photographs, guardian contact details and payment records.

- Never commit real databases, backups, logs, token files, recovery files, activation material or student photos to GitHub.
- Use synthetic test data only.
- Restrict access to the Windows user account and Google account used by CCMS.
- The application has not undergone an independent security audit. Test it in a non-production environment before using it with real records.

## Testing status

The v5.1.2 GitHub Actions release workflow completed successfully, including release sanity tests, Windows application packaging and Windows installer creation.

Automated release checks do not replace testing on supported Windows computers. The following areas should be tested on the target environment before production use:

- GUI workflows and accessibility
- Printing and print preview
- WhatsApp handoff
- Real Google sign-in and Drive authorization
- Backup, restore and recovery scenarios
- Upgrade behavior using a copy of an existing database

The System Health panel is diagnostic; it does not automatically repair data.

## Documentation

- [Bengali README](README_BN.md)
- [Google Drive backup and restore setup](docs/GOOGLE_DRIVE_SETUP.md)
- [Contributing guide](CONTRIBUTING.md)
- [Security policy](SECURITY.md)

## Contributing

Contributions are welcome. Please read [CONTRIBUTING.md](CONTRIBUTING.md), use synthetic data in tests, and report security issues privately as described in [SECURITY.md](SECURITY.md).

## License

CCMS is distributed under the [MIT License](LICENSE).

---

**Maintainer/publisher metadata in the application:** Satu Kumar Bala.

For bugs, feature requests and improvements, please [open an issue](https://github.com/satubala/ccms/issues).
