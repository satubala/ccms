# CCMS — Coaching Center Management Software

[![Latest release](https://img.shields.io/github/v/release/satubala/ccms?display_name=tag)](https://github.com/satubala/ccms/releases/latest)
[![License: MIT](https://img.shields.io/badge/License-MIT-blue.svg)](LICENSE)

**Run the day-to-day work of a coaching centre in one place.** CCMS brings student records, attendance, fee collection, payment tracking, outstanding balances, printable receipts and backup tools together in an offline-first Windows desktop application.

Designed for coaching centres that want a practical, locally managed system, CCMS keeps its working database on the computer and offers optional Google Drive backup for recovery on another PC.

> **Platform:** Windows 10/11 (64-bit) · **Current version:** [v5.2.0](https://github.com/satubala/ccms/releases/tag/v5.2.0) · **License:** MIT

---

## At a glance

| | |
| --- | --- |
| **What it manages** | Students, attendance, fees, payments, dues and receipts |
| **Data storage** | Local SQLite database |
| **Backup options** | Local database/full backup and optional Google Drive backup |
| **Sign-in** | Verified Google administrator sign-in |
| **Interface** | Bengali-language desktop interface; light, dark and system themes |
| **Built with** | Python 3.13, PySide6 and SQLite |

## See CCMS in action

The screenshots below show the Bengali-language interface.

| Dashboard | Student management |
| --- | --- |
| ![CCMS dashboard](docs/dashboard.png) | ![Student management](docs/student-management.png) |

| Fee collection | Transactions and receipts |
| --- | --- |
| ![Fee collection](docs/fee-collection.png) | ![Transactions and receipts](docs/transaction-and-receipt.png) |

| Outstanding fees |
| --- |
| ![Outstanding fees](docs/due-fees-management.png) |

## What you can do with CCMS

### Student and academic management

- Maintain student profiles and student photographs.
- Record class, shift, batch and roll as separate fields.
- Assign multiple batches within a class.
- Keep student lists consistently ordered by class, shift, batch, numeric roll number and name.
- Use the recycle-bin workflow for records that have been removed from the active lists.

### Attendance

- Record and review student attendance by date.
- Keep attendance records linked to student profiles.

### Fee collection and financial tracking

- Collect multiple fee categories in a single payment.
- Record admission, monthly, arrears, examination and other fees as separate line items.
- Allocate monthly-fee amounts to the relevant months.
- Preserve the breakdown of arrears and other fee categories.
- Review payment history and outstanding balances.
- Calculate monthly dues from itemized allocations as well as supported legacy monthly-payment records.

### Receipts, printing and exports

- Generate an A4 receipt with two copies: one for the student/guardian and one for the office.
- Show itemized payment details and the amount in words.
- Save generated receipts as PDF.
- Print a clean receipt layout with a centered **PAID** watermark.
- Add optional coaching-centre identity details to receipts: logo, centre name, establishment year, address, contact phone and head name. Unset fields are omitted.
- Export student and transaction data to CSV, Excel and PDF.
- Share payment messages through WhatsApp using the system browser.

### Backup, restore and data recovery

- Create a verified SQLite database backup.
- Create a full ZIP backup containing the database, student photos and saved receipt PDFs.
- Restore a database or a full backup, with validation and a pre-restore safety copy.
- Optionally back up to Google Drive and restore on another PC using the same Google account.
- Queue cloud backups after meaningful database changes and retry pending work while CCMS is running and Drive is connected.

**Important:** Google Drive backup is a backup-and-restore facility, not live multi-computer synchronization. Drive backups are not client-side encrypted; anyone with access to the connected Google Drive account may be able to access their contents.

### Sign-in, settings and maintenance

- Verify the administrator through Google OpenID Connect.
- Resume a persistent local administrator session protected by Windows DPAPI.
- Choose light, dark or system appearance.
- Check for GitHub releases from Settings, with optional startup checks.
- Download official installers and verify their SHA-256 hash.
- Keep rotating diagnostic logs and a schema-migration ledger.
- Inspect the read-only System Health panel for database integrity, foreign-key checks, migration history, disk space, latest backup time and record counts.

The System Health panel reports diagnostic information; it does not automatically repair data.

## Typical daily workflow

1. **Register students** and enter their class, shift, batch, roll and contact information.
2. **Record attendance** as part of the centre's daily routine.
3. **Collect fees** by selecting the relevant fee categories and, where applicable, allocating monthly fees to specific months.
4. **Review transactions and dues** to follow payment history and outstanding balances.
5. **Issue receipts** for students/guardians and retain the office copy.
6. **Back up the data** regularly so it can be recovered if the computer needs to be replaced.

## Download and install

The recommended way to install CCMS is to use the official Windows installer.

1. Open the [CCMS Releases page](https://github.com/satubala/ccms/releases).
2. Select the latest release.
3. Download `CCMS_Setup.exe` from the release's **Assets** section.
4. Run the installer and follow the Windows prompts.

If the installer is not yet attached to a release, check the [Windows installer workflow](https://github.com/satubala/ccms/actions/workflows/build-windows.yml). A successful workflow run may provide a `CCMS-Windows-Installer` artifact ZIP; download and extract it, then run `CCMS_Setup.exe`.

> Download installers only from this repository's official GitHub Releases or Actions artifacts. Before upgrading, create a backup from within CCMS. **Do not delete the CCMS application-data folder when updating.**

## Data location and backup advice

CCMS stores its local application data under:

```text
%APPDATA%\CCMS
```

The folder contains the SQLite database, backups, diagnostic logs, student photos, generated receipt PDFs (in the `receipts` folder) and related application files.

- Create a complete backup before installing an update.
- Keep a separate copy of important backups in a safe location.
- Do not remove the application-data folder during an upgrade.
- Test restore procedures with a backup copy before relying on them for important records.

### Google Drive backup setup

Google Drive backup is configured separately from administrator sign-in. The official Windows installer includes the required Google Desktop OAuth client configuration, so users of the official installer do not need to create a Google Cloud project or manually copy an OAuth JSON file.

1. In CCMS, open **Settings → Backup**.
2. Connect Google Drive and complete the Google authorization prompt.
3. Confirm that the expected Google account is shown.

For a source/developer build, follow the maintainer configuration notes in the [Google Drive setup guide](docs/GOOGLE_DRIVE_SETUP.md). The sign-in and Drive authorization flows use separate scopes and token storage.

### Moving CCMS to another computer

Before replacing or resetting a PC, create a full backup and make sure the latest backup has completed. A full backup contains the database, student photos and saved receipt PDFs.

For a replacement PC using Google Drive:

1. Install CCMS from the official installer.
2. On the Admin Login screen, choose **Google Drive থেকে পুরোনো ডেটা Restore**.
3. Sign in to the same Google account that holds the backup and approve access.
4. Allow CCMS to download, validate and restore the backup, then restart when prompted.
5. Sign in with the Google account linked to that database.

The persistent local sign-in session is tied to the original Windows user profile; it is not transferred as part of the backup. If you are moving to a new Windows account or PC, expect to complete Google sign-in again. For the exact Drive restore flow and limitations, see the [Google Drive setup guide](docs/GOOGLE_DRIVE_SETUP.md).

### Troubleshooting

- **Google sign-in does not complete:** Check the internet connection and Windows date/time, then retry. Initial administrator verification requires internet access.
- **Google Drive will not connect or upload:** Confirm that the intended Google account is available and authorized, check the internet connection, and leave CCMS open so pending backup work can retry. Check the latest backup time in System Health before relying on a cloud copy.
- **A backup is missing or too old:** Do not assume a queued backup has uploaded. Keep CCMS open with Drive connected and verify that a newer successful backup is shown before shutting down or replacing the PC.
- **Restore is requested on a new PC:** Use the same Google account that owns the CCMS backup. Do not try to use the old PC's Windows session as a recovery credential.
- **CCMS behaves unexpectedly after an update:** Close CCMS, preserve the entire `%APPDATA%\CCMS` folder, and do not delete or overwrite its database files. Keep a copy of the folder and contact the maintainer with the app version and a description of the issue. Do not send real student data in a public issue.

If recovery is needed, preserve the original data folder and all available backups before attempting further changes. Restore a known-good backup through CCMS rather than manually replacing a live SQLite database.

## Administrator sign-in

CCMS uses Google OpenID Connect to verify and link the administrator account. An internet connection is required for the initial sign-in. After successful verification, CCMS can resume a Windows DPAPI-protected local session for the same Windows user during temporary internet outages. This is **not** a separate offline-password login.

For an existing database created before Google sign-in was introduced, CCMS may request the previous administrator credentials once to verify ownership during account linking. Back up the database before upgrading and follow the in-app migration prompts.

The persistent session is tied to the current Windows user profile. Anyone able to use that same unlocked Windows account may be able to open CCMS. On shared computers, sign out when finished and protect the Windows account.

## Run from source

### Requirements

- Windows 10/11, 64-bit
- Python 3.13, 64-bit
- Packages listed in `requirements.txt`

### Setup

Open PowerShell in the project folder:

```powershell
py -3.13 -m venv .venv
.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
python main.py
```

Alternatively, run `run_windows.bat` on Windows.

## Build the Windows installer

To build the application locally:

1. Run `build_exe.bat` to create the PyInstaller application folder.
2. Install Inno Setup 6 or 7.
3. Run `build_setup.bat` to create `installer_output/CCMS_Setup.exe`.

Build scripts may download packages from PyPI. Review dependency versions and build output before distributing an installer. The repository's source files do not include a prebuilt executable.

## Testing and project status

The repository uses GitHub Actions to check the application and its backup-related code. The latest recorded cloud-backup test run completed successfully, including Python compilation and seven automated tests covering archive restore, database/student-photo/receipt restoration, path-traversal rejection, archive-stream cleanup, Google identity verification and persistent-session behavior.

- [Cloud backup tests](https://github.com/satubala/ccms/actions/runs/52550970744)
- [Windows release build](https://github.com/satubala/ccms/actions/runs/52550970844)

Automated checks do not replace testing on every supported Windows computer. Before production use, test the installer, GUI workflows, printing, WhatsApp handoff, backup and restore, and upgrades using a copy of the existing database. The application has not undergone an independent security audit.

## Privacy and security

CCMS data may include personally identifiable information, student photographs, guardian contact details and payment records.

- Do not commit real databases, backups, logs, recovery files, OAuth client secrets or student photographs to GitHub.
- Use synthetic data for development and testing.
- Protect backup files and recovery material; share them only with the intended administrator.
- Review the [Security Policy](SECURITY.md) before reporting a security concern.

## Documentation and support

- [Bengali README](README_BN.md)
- [Google Drive setup guide](docs/GOOGLE_DRIVE_SETUP.md)
- [Changelog](CHANGELOG.md)
- [Contributing guide](CONTRIBUTING.md)
- [Security policy](SECURITY.md)
- [GitHub Issues — bug reports and feature requests](https://github.com/satubala/ccms/issues)

## License

CCMS is distributed under the [MIT License](LICENSE).

---

**Maintainer / publisher:** Satu Kumar Bala

For bug reports, feature requests or suggestions, please [open an issue](https://github.com/satubala/ccms/issues).
