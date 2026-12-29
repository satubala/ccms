# CCMS — Coaching Center Management Software

[![সর্বশেষ রিলিজ](https://img.shields.io/github/v/release/satubala/ccms?display_name=tag)](https://github.com/satubala/ccms/releases/latest)
[![MIT License](https://img.shields.io/badge/License-MIT-blue.svg)](LICENSE)

**CCMS** হলো কোচিং সেন্টারের প্রশাসনিক কাজ পরিচালনার জন্য Windows desktop application। এটি Python ও PySide6 দিয়ে তৈরি এবং স্থানীয় তথ্য SQLite database-এ সংরক্ষণ করে। অ্যাপটি offline-first; তবে প্রথম Google Sign-In এবং Google Drive ব্যবহারের জন্য ইন্টারনেট প্রয়োজন।

| বিষয় | তথ্য |
| --- | --- |
| বর্তমান সংস্করণ | [v5.1.10](https://github.com/satubala/ccms/releases/tag/v5.1.10) |
| প্ল্যাটফর্ম | Windows 10/11 (64-bit) |
| প্রযুক্তি | Python 3.13, PySide6, SQLite |
| ধরন | Offline-first Desktop Application |
| লাইসেন্স | MIT |

## ডাউনলোড ও ইনস্টল

Windows Installer-এর জন্য [CCMS v5.1.10 Release](https://github.com/satubala/ccms/releases/tag/v5.1.10) পেজ খুলুন। Release workflow সম্পন্ন হয়ে installer আপলোড হলে **Assets** অংশ থেকে `CCMS_Setup.exe` ডাউনলোড করুন। Installer এখনো তালিকায় না এলে [v5.1.10 release workflow](https://github.com/satubala/ccms/actions/runs/52497247060)-এ বর্তমান অবস্থা দেখুন। এই installer-এ আপডেট করা রসিদ ডিজাইন রয়েছে: কোচিংয়ের লোগো ও প্রতিষ্ঠানের নাম পাশাপাশি, আর প্রতিষ্ঠার বছর, ঠিকানা ও ফোন নম্বর সুন্দরভাবে তথ্য-টেবিলে সাজানো হয়েছে।

বিকল্পভাবে [Build Windows installer workflow](https://github.com/satubala/ccms/actions/workflows/build-windows.yml) খুলে successful run নির্বাচন করুন। **Artifacts** অংশ থেকে `CCMS-Windows-Installer` ZIP ডাউনলোড করে Extract করুন, তারপর `CCMS_Setup.exe` চালান। সর্বশেষ যাচাইকৃত manual build: [run #52497247060](https://github.com/satubala/ccms/actions/runs/52497247060)। Artifact ১৪ দিন সংরক্ষিত থাকে।

> শুধু এই repository-এর official GitHub Releases বা Actions artifacts থেকে installer ডাউনলোড করুন। Update করার আগে অ্যাপের ভেতর থেকে সম্পূর্ণ backup নিন। Upgrade-এর সময় application-data folder মুছবেন না।

## স্ক্রিনশট

নিচের স্ক্রিনশটগুলো CCMS-এর বাংলা interface থেকে নেওয়া।

| Dashboard | শিক্ষার্থী ব্যবস্থাপনা |
| --- | --- |
| ![CCMS dashboard](docs/dashboard.png) | ![Student management](docs/student-management.png) |

| ফি সংগ্রহ | লেনদেন ও রসিদ |
| --- | --- |
| ![Fee collection](docs/fee-collection.png) | ![Transactions and receipts](docs/transaction-and-receipt.png) |

| বকেয়া ফি |
| --- |
| ![Outstanding fees](docs/due-fees-management.png) |

## প্রধান ফিচার

- শিক্ষার্থী ও শিক্ষার্থীর ছবি ব্যবস্থাপনা; শ্রেণি, শিফট ও ব্যাচ আলাদা তথ্য হিসেবে সংরক্ষণ
- একই শ্রেণির একাধিক ব্যাচ এবং শ্রেণি → শিফট → ব্যাচ → সংখ্যাগত রোল → নাম অনুযায়ী শিক্ষার্থী তালিকা সাজানো
- উপস্থিতি ব্যবস্থাপনা
- একবারে একাধিক খাতে ফি সংগ্রহ; ভর্তি ফি, মাসিক বেতন, বকেয়া, পরীক্ষার ফি ও অন্যান্য ফি আলাদা বিবরণসহ সংরক্ষণ
- মাসিক ফি নির্দিষ্ট মাসে বরাদ্দ; বকেয়া ও অন্যান্য খাতের আলাদা হিসাব এবং পুরোনো payment history অক্ষুণ্ণ রাখা
- Itemized monthly allocation এবং আগের পদ্ধতির monthly payment—দুই ধরনের তথ্য ধরে dashboard-এর মাসিক বকেয়া হিসাব
- পেমেন্ট ইতিহাস, বকেয়া হিসাব এবং এক A4 পাতায় শিক্ষার্থী/অভিভাবক ও অফিসের জন্য দুই কপি বিস্তারিত রসিদ; কথায় টাকার পরিমাণসহ, PDF স্বয়ংক্রিয়ভাবে সংরক্ষণ
- আধুনিক print-friendly রসিদ, হালকা centered **PAID** watermark, পাশাপাশি লোগো ও প্রতিষ্ঠানের নাম এবং সাজানো প্রতিষ্ঠানের তথ্য-টেবিল
- রসিদে ঐচ্ছিক কোচিং পরিচিতি: লোগো, প্রতিষ্ঠানের নাম, প্রতিষ্ঠার বছর, ঠিকানা, যোগাযোগের ফোন এবং প্রধানের নাম; কোনো তথ্য সেট না থাকলে সেটি রসিদে দেখানো হয় না
- Dashboard, লেনদেন এবং Recycle Bin
- CSV, Excel ও PDF Export
- সিস্টেম ব্রাউজারের মাধ্যমে WhatsApp পেমেন্ট বার্তা শেয়ার
- SQLite Backup ও Restore; Restore-এর আগে safety copy এবং integrity check
- Google Drive-এ পূর্ণ Backup এবং একই Google account ব্যবহার করে অন্য PC-তে Restore
- যাচাইকৃত Google OpenID Connect-ভিত্তিক Admin Sign-In
- Windows DPAPI-সুরক্ষিত persistent local Admin session
- Light, Dark ও System theme
- Settings থেকে GitHub-এর সর্বশেষ release check, optional startup check, official installer download ও SHA-256 verification
- Rotating diagnostic log এবং schema migration ledger
- Read-only System Health panel: database integrity, foreign-key check, migration history, disk space, সর্বশেষ backup time এবং record count

System Health panel শুধু অবস্থা দেখায়; এটি স্বয়ংক্রিয়ভাবে ডেটা repair করে না। বাস্তব ব্যবহারের আগে সমর্থিত Windows কম্পিউটারে সব workflow পরীক্ষা করুন।

## প্রয়োজনীয়তা

- Windows 10/11, 64-bit
- সোর্স থেকে চালানো বা build করার জন্য Python 3.13 x64
- `requirements.txt`-এ থাকা dependency

## সোর্স থেকে চালানো

PowerShell-এ project folder খুলে চালান:

```powershell
py -3.13 -m venv .venv
.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
python main.py
```

Windows-এ বিকল্পভাবে `run_windows.bat` চালানো যায়।

## Windows Installer নিজে Build করা

1. `build_exe.bat` চালিয়ে PyInstaller application folder তৈরি করুন।
2. Inno Setup 6 অথবা 7 ইনস্টল করুন।
3. `build_setup.bat` চালিয়ে `installer_output/CCMS_Setup.exe` তৈরি করুন।

Build script PyPI থেকে package download করতে পারে। Installer বিতরণের আগে dependency version এবং build output যাচাই করুন। Repository-এর source files-এর মধ্যে prebuilt executable রাখা নেই।

## ডেটা সংরক্ষণের স্থান ও Backup

CCMS-এর local application data থাকে:

```text
%APPDATA%\CCMS
```

এই folder-এ SQLite database, backup, log, শিক্ষার্থীর ছবি, তৈরি করা রসিদ PDF (`receipts` folder) এবং প্রয়োজনীয় application files থাকে।

- Upgrade-এর আগে অ্যাপের ভেতর থেকে সম্পূর্ণ backup নিন।
- গুরুত্বপূর্ণ backup-এর আলাদা copy নিরাপদ স্থানে রাখুন।
- Update করার সময় application-data folder মুছবেন না।

**Google Drive Backup:** CCMS SQLite database ও শিক্ষার্থীর ছবিসহ পূর্ণ cloud backup তৈরি করতে পারে এবং Google authorization-এর পর অন্য PC-তে Restore করতে পারে। এটি backup/restore সুবিধা—একাধিক কম্পিউটারের live synchronization নয়। OAuth configuration ও security limitation জানতে [Google Drive setup](docs/GOOGLE_DRIVE_SETUP.md) দেখুন।

## Admin Sign-In ও Local Session

CCMS administrator account যাচাই ও link করার জন্য Google OpenID Connect ব্যবহার করে। প্রথম Sign-In-এর সময় ইন্টারনেট প্রয়োজন। সফল verification-এর পর Windows DPAPI-সুরক্ষিত local session তৈরি হয়; ফলে একই Windows user সাময়িক internet outage হলেও CCMS আবার খুলতে পারেন। এটি persistent local session, আলাদা offline password login নয়।

Google Sign-In চালুর আগের database হলে account link করার সময় ownership যাচাইয়ের জন্য একবার পুরোনো administrator credential চাওয়া হতে পারে। Upgrade-এর আগে database backup নিন এবং অ্যাপের migration নির্দেশনা অনুসরণ করুন।

এই session বর্তমান Windows user profile-এর সঙ্গে যুক্ত। একই unlocked Windows account ব্যবহার করতে পারলে অন্য কেউও CCMS খুলতে পারে। Shared computer-এ কাজ শেষে অবশ্যই **Logout** করুন।

## Google Drive Backup-এর আচরণ

- Google Drive backup authorization, CCMS Google Admin Sign-In থেকে আলাদা। **Settings → Backup** থেকে Drive connect করুন এবং প্রদর্শিত account যাচাই করুন।
- Database-এ গুরুত্বপূর্ণ পরিবর্তন হলে পূর্ণ backup queue-তে যোগ হয়।
- Upload ব্যর্থ হলে বা computer offline থাকলে pending backup queue-তে থাকে। অ্যাপ চালু এবং Drive connected থাকা অবস্থায় internet ফিরে এলে retry হয়।
- Drive backup client-side encrypted নয়। Connected Google Drive account-এ প্রবেশাধিকার থাকা ব্যক্তি backup-এর তথ্য দেখতে পারেন।

### Google OAuth Setup

Google Desktop OAuth client JSON ফাইলটি `%APPDATA%\CCMS\google_oauth_client.json` স্থানে রাখুন। Admin Sign-In এবং Drive authorization-এ একই Desktop OAuth client configuration ব্যবহৃত হলেও authorization scope আলাদা।

## গোপনীয়তা ও নিরাপত্তা

Database-এ ব্যক্তিগত তথ্য, শিক্ষার্থীর ছবি, অভিভাবকের যোগাযোগের তথ্য এবং payment record থাকতে পারে।

- বাস্তব database, backup, log, recovery file, activation material বা শিক্ষার্থীর ছবি GitHub-এ commit করবেন না।
- Test-এর জন্য synthetic (কৃত্রিম) data ব্যবহার করুন।
- Recovery material নিরাপদে রাখুন এবং শুধু নির্ধারিত administrator-এর সঙ্গে শেয়ার করুন।

এই সফটওয়্যার এখনো স্বাধীন security audit-এর মধ্য দিয়ে যায়নি। বাস্তব তথ্য ব্যবহারের আগে source review করুন এবং production-এর বাইরে পরীক্ষা করুন।

## পরীক্ষার অবস্থা

v5.1.10-এর updater pull request-এর জন্য automated tests এবং Windows application/installer build সফল হয়েছে। v5.1.10 tag-এর release workflow বর্তমানে [run #119](https://github.com/satubala/ccms/actions/runs/52497247060)-এ চলছে; workflow শেষ না হওয়া পর্যন্ত Release-এর Assets অংশে installer নাও দেখা যেতে পারে। CI সফল হলেও Windows কম্পিউটারে হাতে-কলমে পরীক্ষা জরুরি।

Target Windows computer-এ বিশেষভাবে পরীক্ষা করুন:

- GUI workflow ও accessibility
- PyInstaller application এবং Inno Setup installer
- Printing ও print preview
- WhatsApp handoff
- বাস্তব Backup, Restore ও recovery
- পুরোনো database-এর copy দিয়ে upgrade

## ডকুমেন্টেশন

- [English README](README.md)
- [Changelog](CHANGELOG.md)
- [পুরোনো বাংলা v5.0.0 release notes](CHANGELOG_v5.0.0_BN.md)
- [Contributing guide](CONTRIBUTING.md)
- [Security policy](SECURITY.md)

## অবদান

Bug fix ও উন্নয়নে অবদান স্বাগত। অবদান রাখার আগে [CONTRIBUTING.md](CONTRIBUTING.md) পড়ুন, test-এ synthetic data ব্যবহার করুন এবং security issue জানানোর জন্য [SECURITY.md](SECURITY.md)-এর নির্দেশনা অনুসরণ করুন।

## লাইসেন্স

CCMS [MIT License](LICENSE)-এর অধীনে প্রকাশিত।

---

**Application-এর maintainer/publisher metadata:** Satu Kumar Bala।

Bug report, feature request বা উন্নয়নের প্রস্তাব জানাতে [GitHub Issue খুলুন](https://github.com/satubala/ccms/issues)।
