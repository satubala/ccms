# CCMS — Coaching Center Management Software

**Version:** 5.0.0  
**Platform:** Windows 10/11 (64-bit)  
**Stack:** Python, PySide6, SQLite  
**Project type:** Offline-first desktop application

CCMS is a desktop application for coaching-centre administration. The current source includes student records, attendance, fee and payment records, receipts, reports, WhatsApp message sharing, administrator recovery tools, and SQLite backup/restore.

## Features in this release

- Student records and student-photo management
- Attendance management
- Fees, payments, outstanding balances and receipts
- Dashboard, transactions and recycle-bin workflows
- CSV, Excel and PDF export features
- WhatsApp payment-message sharing through the system browser
- SQLite backup and restore, including a pre-restore safety copy and integrity checks
- Administrator login with salted PBKDF2 password hashing, recovery key and USB recovery file
- Light, dark and system themes
- Rotating diagnostic logs
- Schema migration ledger
- Read-only System Health panel for database integrity, foreign-key checks, migration history, disk space, latest backup time and record counts

Feature availability and behavior should be verified on the target Windows environment before production use. System Health is diagnostic and does not automatically repair data.

## Requirements

- Windows 10/11, 64-bit
- Python 3.13 x64 for running from source/building
- Dependencies listed in `requirements.txt`
- Inno Setup 6 or 7 to build the Windows installer

## Run from source

```powershell
py -3.13 -m venv .venv
.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
python main.py
```

Alternatively, on Windows, run `run_windows.bat`.

## Build

1. Run `build_exe.bat` to create the PyInstaller application folder.
2. Install Inno Setup 6 or 7.
3. Run `build_setup.bat` to create `installer_output/CCMS_Setup.exe`.

The build scripts may download packages from PyPI. Review dependency versions and build output before distributing an installer. The repository does not include a prebuilt executable.

## Data location and backup

CCMS stores its local application data under:

```text
%APPDATA%\CCMS
```

This includes the SQLite database, backups, logs and student photos. Before upgrading an existing installation, create a complete backup from within the application and retain the backup separately. Do not delete the application-data folder when updating the program.

**Important:** This is an offline-first, per-computer application. The current release does not provide multi-computer live synchronization or cloud backup. Do not assume that separate installations share data.

## Privacy and security

The database can contain personally identifiable information, student photographs, guardian contact details and payment records. Never commit real databases, backups, logs, recovery files, activation material, or student photos to GitHub. Use synthetic test data only. Keep recovery materials secure and share them only with the intended administrator.

The application has not yet undergone an independent security audit. Review the source and test it in a non-production environment before using it with real records.

## Testing status

The release-preparation checks cover source syntax, repository packaging and basic SQLite schema sanity. They do not replace Windows testing. The following still require testing on supported Windows systems:

- GUI workflows and accessibility
- PyInstaller executable and Inno Setup installer
- Printing and print preview
- WhatsApp handoff
- Real backup, restore and recovery scenarios
- Upgrade behavior using a copy of an existing production database

See `CHANGELOG_v5.0.0_BN.md` for the Bengali release notes. The project also includes `README_BN.md`.

## Contributing

Contributions are welcome. Please read [CONTRIBUTING.md](CONTRIBUTING.md), use synthetic data in tests, and report security issues privately as described in [SECURITY.md](SECURITY.md).

## License

CCMS is distributed under the MIT License. See [LICENSE](LICENSE).

---

**Maintainer/publisher metadata in the application:** Satu Kumar Bala.  
Please open an issue or pull request for bugs, feature requests and improvements.
