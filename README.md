# CCMS — Coaching Center Management Software

[![Latest release](https://img.shields.io/github/v/release/satubala/ccms?display_name=tag)](https://github.com/satubala/ccms/releases/latest)
[![License: MIT](https://img.shields.io/badge/License-MIT-blue.svg)](LICENSE)

**CCMS** is an offline-first desktop application for coaching-centre administration, built with Python and PySide6 and using SQLite for local data storage.

| Detail | Information |
| --- | --- |
| Current release | [v5.1.5](https://github.com/satubala/ccms/releases/latest) |
| Platform | Windows 10/11 (64-bit) |
| Technology | Python 3.13, PySide6, SQLite |
| Application type | Offline-first desktop software |
| License | MIT |

## Download and install

**For Windows users:** the Windows installer is built automatically by GitHub Actions. Download the latest successful build from the [Build Windows installer workflow](https://github.com/satubala/ccms/actions/workflows/build-windows.yml): open the latest successful run, find **Artifacts**, download `CCMS-Windows-Installer`, extract the ZIP, then run `CCMS_Setup.exe`. If a versioned GitHub Release is published, its installer will also be available from the [Releases page](https://github.com/satubala/ccms/releases).

> Only download the installer from this repository's official Releases page. Back up existing application data before installing an update.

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

- Student records and student-photo management
- Attendance management
- Fee and payment records, outstanding balances and receipts
- Dashboard, transactions and recycle-bin workflows
- CSV, Excel and PDF export features
- WhatsApp payment-message sharing through the system browser
- SQLite backup and restore, including a pre-restore safety copy and integrity checks
- Optional Google Drive backup on local data changes and restore on a replacement PC using the same Google account
- Google-only administrator sign-in using verified OpenID Connect identity (no local password or recovery-key login)
- Light, dark and system themes
- Rotating diagnostic logs
- Schema migration ledger
- Read-only System Health panel for database integrity, foreign-key checks, migration history, disk space, latest backup time and record counts

Feature availability and behavior should be verified on the target Windows environment before production use. The System Health panel is diagnostic; it does not automatically repair data.

## Run from source

### Requirements

- Windows 10/11, 64-bit
- Python 3.13 x64
- Dependencies listed in `requirements.txt`

### Setup

Open PowerShell in the project folder and run:

```powershell
py -3.13 -m venv .venv
.venv\Scripts\Activate.ps1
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

The build scripts may download packages from PyPI. Review dependency versions and build output before distributing an installer. The repository does not include a prebuilt executable in its source files; download the packaged installer from the Releases page.

## Data location and backups

CCMS stores its local application data under:

```text
%APPDATA%\CCMS
```

This folder includes the SQLite database, backups, logs and student photos.

- Create a complete backup from within the application before upgrading.
- Keep a separate copy of important backups.
- Do not delete the application-data folder when updating the program.

**Google Drive backup:** CCMS can create a complete cloud backup of its SQLite database and student photos, then restore it on a replacement PC after Google sign-in. This is backup/restore, not live multi-computer synchronization. See [Google Drive setup](docs/GOOGLE_DRIVE_SETUP.md) for OAuth configuration and security limitations.

## Administrator sign-in\n\nCCMS uses Google OpenID Connect as its only administrator sign-in method. Each launch requires an online Google sign-in; there is no offline login, local password fallback, Recovery Key login or USB recovery login. The Google identity is verified from Google's signed ID token (issuer, audience, expiry and nonce). The stable Google subject ID, not the email address alone, is bound to the local database.\n\nFor an existing database created before Google sign-in, the previous Admin username/password is requested once during migration to prove ownership. After successful linking, CCMS removes the legacy password and recovery hashes from the database and deletes the default recovery files in `%APPDATA%\\CCMS`. Keep a separate backup before upgrading.\n\n## Privacy and security

The database can contain personally identifiable information, student photographs, guardian contact details and payment records.

- Never commit real databases, backups, logs, recovery files, activation material or student photos to GitHub.
- Use synthetic test data only.
- Keep recovery materials secure and share them only with the intended administrator.

The application has not yet undergone an independent security audit. Review the source and test it in a non-production environment before using it with real records.

## Testing status

The GitHub Actions workflows build the Windows installer and run automated release-preparation and database sanity checks. A successful CI build does not replace hands-on testing on supported Windows systems.

The following areas still require testing on target Windows computers:

- GUI workflows and accessibility
- PyInstaller executable and Inno Setup installer
- Printing and print preview
- WhatsApp handoff
- Real backup, restore and recovery scenarios
- Upgrade behavior using a copy of an existing production database

## Documentation

- [Bengali README](README_BN.md)
- [Bengali v5.0.0 release notes](CHANGELOG_v5.0.0_BN.md) (historical)
- [Contributing guide](CONTRIBUTING.md)
- [Security policy](SECURITY.md)

## Contributing

Contributions are welcome. Please read [CONTRIBUTING.md](CONTRIBUTING.md), use synthetic data in tests, and report security issues privately as described in [SECURITY.md](SECURITY.md).

## License

CCMS is distributed under the [MIT License](LICENSE).

---

**Maintainer/publisher metadata in the application:** Satu Kumar Bala.

For bugs, feature requests and improvements, please [open an issue](https://github.com/satubala/ccms/issues).


## Google sign-in session and Drive auto-backup

- The first administrator sign-in requires an internet connection and verifies the linked Google account using OpenID Connect.
- After successful sign-in, CCMS stores only the verified Google account subject and email in a Windows DPAPI-protected local session. It does not store the Google password or OIDC access/refresh tokens.
- The session persists across app restarts and temporary internet outages. It does not expire automatically. Use **Logout** in the application to clear it; the next launch then requires online Google sign-in.
- This persistent session is tied to the current Windows user profile. Anyone who can use that same unlocked Windows account can open CCMS, so explicitly log out on shared computers.
- Google Drive backup authorization is separate from CCMS Google Admin sign-in. Configure it in **Settings → Backup** and verify the displayed Drive account.
- Meaningful database changes are queued for a debounced full backup. If Drive upload fails or the computer is offline, the pending backup remains queued and the app retries while it is running and Drive is connected.
- A Drive backup is not client-side encrypted. Anyone with access to the connected Drive account can access its contents.

### OAuth setup

Place the Google Desktop OAuth client JSON at `%APPDATA%\\CCMS\\google_oauth_client.json`. The same Desktop OAuth client configuration is used by the separate sign-in and Drive authorization flows; the authorization scopes remain separate.
