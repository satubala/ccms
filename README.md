# CCMS — Coaching Center Management Software

[![Latest release](https://img.shields.io/github/v/release/satubala/ccms?display_name=tag)](https://github.com/satubala/ccms/releases/latest)
[![License: MIT](https://img.shields.io/badge/License-MIT-blue.svg)](LICENSE)

**CCMS** is an offline-first Windows desktop application for coaching-centre administration. It is built with Python and PySide6 and stores its working data locally in SQLite.

| Detail | Information |
| --- | --- |
| Current release | [v5.1.10](https://github.com/satubala/ccms/releases/tag/v5.1.10) |
| Platform | Windows 10/11 (64-bit) |
| Technology | Python 3.13, PySide6, SQLite |
| Application type | Offline-first desktop software |
| License | MIT |

## Download and install

The Windows installer is published through the [CCMS v5.1.10 release page](https://github.com/satubala/ccms/releases/tag/v5.1.10). Open the release and download `CCMS_Setup.exe` from **Assets** when the release workflow has finished uploading it. If the installer is not listed yet, check the [v5.1.10 release workflow](https://github.com/satubala/ccms/actions/runs/52497247060) for its current status. The installer includes the updated receipt layout: the coaching logo and centre name appear side by side, with establishment year, address and phone arranged neatly in the centre-information table.

You can also open the [Build Windows installer workflow](https://github.com/satubala/ccms/actions/workflows/build-windows.yml), select a successful run, and download the `CCMS-Windows-Installer` artifact ZIP. Extract the ZIP and run `CCMS_Setup.exe`. The latest verified manual build is [run #52497247060](https://github.com/satubala/ccms/actions/runs/52497247060). Its artifact is retained for 14 days.

> Download installers only from this repository's official GitHub Releases or Actions artifacts. Back up existing application data before installing an update. Do not delete the application-data folder when upgrading.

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

- Student records and student-photo management, with separate class, shift and batch fields; multiple batches can be assigned within a class
- Student lists sorted by class → shift → batch → numeric roll number → name across relevant lists and exports
- Attendance management
- Multi-category fee collection in one payment, with separately recorded admission, monthly, arrears, exam and other-fee line items
- Month-wise allocation of monthly fees, while preserving arrears and other fee breakdowns and legacy payment history
- Payment history and outstanding balances calculated from itemized monthly allocations as well as legacy monthly payments
- Two A4 receipt copies (student/guardian and office) with itemized amounts and the amount in words, automatically saved as PDF
- Modern print-friendly receipt with a pale centered **PAID** watermark, side-by-side logo and centre name, and a structured centre-information table
- Optional coaching identity on receipts: logo, centre name, establishment year, address, contact phone and head name; unset fields are omitted
- Dashboard, transactions and recycle-bin workflows
- CSV, Excel and PDF export features
- WhatsApp payment-message sharing through the system browser
- SQLite backup and restore, including a pre-restore safety copy and integrity checks
- Optional Google Drive backup and restore on a replacement PC using the same Google account
- Google-only administrator sign-in using verified OpenID Connect identity
- Persistent local administrator session protected by Windows DPAPI
- Light, dark and system themes
- GitHub release update checks in Settings, optional startup checks, official installer downloads and SHA-256 verification
- Rotating diagnostic logs and a schema migration ledger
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

The build scripts may download packages from PyPI. Review dependency versions and build output before distributing an installer. The repository does not include a prebuilt executable in its source files.

## Data location and backups

CCMS stores its local application data under:

```text
%APPDATA%\CCMS
```

This folder includes the SQLite database, backups, logs, student photos, generated receipt PDFs (`receipts` folder) and related application files.

- Create a complete backup from within the application before upgrading.
- Keep a separate copy of important backups.
- Do not delete the application-data folder when updating the program.

**Google Drive backup:** CCMS can create a full cloud backup of its SQLite database and student photos, then restore it on a replacement PC after Google authorization. This is backup/restore, not live multi-computer synchronization. See [Google Drive setup](docs/GOOGLE_DRIVE_SETUP.md) for OAuth configuration and security limitations.

## Administrator sign-in and local session

CCMS uses Google OpenID Connect to link and verify the administrator account. The first sign-in requires an internet connection. After successful verification, a Windows DPAPI-protected local session lets the same Windows user reopen CCMS during temporary internet outages without signing in again. This is a persistent local session, not a separate offline password login.

For an existing database created before Google sign-in, the previous administrator credentials may be requested once to verify ownership during account linking. Back up the database before upgrading and follow the in-app migration prompts.

The persistent session is tied to the current Windows user profile. Anyone who can use that same unlocked Windows account can open CCMS, so explicitly log out on shared computers.

## Google Drive backup behavior

- Google Drive backup authorization is separate from CCMS Google Admin sign-in. Configure it in **Settings → Backup** and verify the displayed Drive account.
- Meaningful database changes are queued for a debounced full backup.
- If Drive upload fails or the computer is offline, the pending backup remains queued and the app retries while it is running and Drive is connected.
- A Drive backup is not client-side encrypted. Anyone with access to the connected Drive account can access its contents.

### OAuth setup

Place the Google Desktop OAuth client JSON at `%APPDATA%\CCMS\google_oauth_client.json`. The same Desktop OAuth client configuration is used by the separate sign-in and Drive authorization flows; their authorization scopes remain separate.

## Privacy and security

The database can contain personally identifiable information, student photographs, guardian contact details and payment records.

- Never commit real databases, backups, logs, recovery files, activation material or student photos to GitHub.
- Use synthetic test data only.
- Keep recovery materials secure and share them only with the intended administrator.

The application has not yet undergone an independent security audit. Review the source and test it in a non-production environment before using it with real records.

## Testing status

The updater pull request's automated tests and Windows application/installer build completed successfully. The v5.1.10 tag-triggered release workflow is tracked in [run #119](https://github.com/satubala/ccms/actions/runs/52497247060); the installer appears in the Release Assets after that workflow completes. CI success does not replace hands-on testing on supported Windows systems.

The following areas still require testing on target Windows computers:

- GUI workflows and accessibility
- PyInstaller executable and Inno Setup installer
- Printing and print preview
- WhatsApp handoff
- Real backup, restore and recovery scenarios
- Upgrade behavior using a copy of an existing production database

## Documentation

- [Bengali README](README_BN.md)
- [Changelog](CHANGELOG.md)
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
