# CCMS — Coaching Center Management Software

**Version:** 5.0.0  
**Platform:** Windows 10/11 (64-bit)  
**Stack:** Python, PySide6, SQLite  
**License:** MIT

CCMS is an offline-first desktop application for coaching-centre administration.

## Features

- Student records and student-photo management
- Attendance management
- Fees, payments, outstanding balances and receipts
- Dashboard, transactions and recycle-bin workflows
- CSV, Excel and PDF export features
- WhatsApp payment-message sharing through the system browser
- SQLite backup and restore with pre-restore safety copy and integrity checks
- Administrator recovery tools
- Light, dark and system themes
- Rotating diagnostic logs and schema migration history
- Read-only System Health diagnostics

Feature availability and behavior should be verified on the target Windows environment before production use. System Health is diagnostic and does not automatically repair data.

## Requirements

- Windows 10/11, 64-bit
- Python 3.13 x64 for running from source/building
- Dependencies in `requirements.txt`
- Inno Setup 6 or 7 to build the Windows installer

## Run from source

```powershell
py -3.13 -m venv .venv
.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
python main.py
```

On Windows, `run_windows.bat` may also be used.

## Build

1. Run `build_exe.bat` to create the PyInstaller application folder.
2. Install Inno Setup 6 or 7.
3. Run `build_setup.bat` to create the installer.

Review dependencies and build output before distributing an installer. The repository release should include source files, not generated build folders.

## Data and backup

CCMS stores local application data under `%APPDATA%\CCMS`. This can include the SQLite database, backups, logs and student photos. Before upgrading an existing installation, create a complete backup from within the application and retain it separately.

**Important:** This is an offline-first, per-computer application. The current release does not provide multi-computer live synchronization or cloud backup.

## Privacy and security

The database may contain student names, photographs, guardian contact details and payment records. Never commit real student data, production databases, backups, logs, recovery files, credentials or private keys to GitHub. Use synthetic test data only.

This project has not undergone an independent security audit. Test in a non-production environment before using it with real records.

## Testing status

Basic source syntax, packaging and SQLite schema sanity checks were performed during release preparation. Windows GUI workflows, installer generation, printing, WhatsApp handoff, and real backup/restore scenarios still require testing on supported Windows systems.

See [README_BN.md](README_BN.md) for Bengali documentation and [CHANGELOG.md](CHANGELOG.md) for release notes.

## Contributing

Contributions are welcome. Please read [CONTRIBUTING.md](CONTRIBUTING.md) and [SECURITY.md](SECURITY.md). Use synthetic data in all tests and examples.

## License

Distributed under the MIT License. See [LICENSE](LICENSE).
