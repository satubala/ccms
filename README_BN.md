# CCMS — Coaching Center Management Software

**সর্বশেষ Stable সংস্করণ:** [v5.1.1](https://github.com/satubala/ccms/releases/tag/v5.1.1)  
**প্ল্যাটফর্ম:** Windows 10/11 (64-bit)  
**প্রযুক্তি:** Python 3.13, PySide6, SQLite  
**ধরণ:** Offline-first Desktop Application  
**লাইসেন্স:** MIT

CCMS কোচিং সেন্টারের প্রশাসনিক কাজ পরিচালনার একটি Windows ডেস্কটপ সফটওয়্যার। ডেটা স্থানীয় SQLite database-এ সংরক্ষিত হয়।

## ডাউনলোড ও ইনস্টল

[সর্বশেষ GitHub Release](https://github.com/satubala/ccms/releases/latest) থেকে `CCMS_Setup.exe` ডাউনলোড করুন।

1. Releases পেজ খুলুন।
2. সর্বশেষ release-এর **Assets** থেকে `CCMS_Setup.exe` ডাউনলোড করুন।
3. Installer চালিয়ে নির্দেশনা অনুসরণ করুন।
4. CCMS চালু করুন।

শুধু এই repository-এর official Releases পেজ থেকে installer ডাউনলোড করুন। Update করার আগে অ্যাপের ভেতর থেকে সম্পূর্ণ backup নিন এবং আলাদা কপি রাখুন। Update করার সময় application-data folder মুছবেন না।

## প্রধান ফিচার

- শিক্ষার্থী ও শিক্ষার্থীর ছবি ব্যবস্থাপনা
- উপস্থিতি ব্যবস্থাপনা
- ফি আদায়, পেমেন্ট, বকেয়া ও রসিদ
- Dashboard, লেনদেন এবং Recycle Bin
- CSV, Excel ও PDF Export
- সিস্টেম ব্রাউজারের মাধ্যমে WhatsApp পেমেন্ট বার্তা শেয়ার
- SQLite Backup ও Restore; Restore-এর আগে safety copy এবং integrity check
- যাচাইকৃত Google OpenID Connect পরিচয়ের মাধ্যমে Google-only Admin Sign-In
- অ্যাপ Restart এবং সাময়িক Internet বিচ্ছিন্নতার পরও Admin session বজায় থাকা
- ঐচ্ছিক Google Drive backup; সংযোগ না থাকলে backup queue-তে রাখা এবং পরে retry
- Light, Dark ও System theme
- Rotating diagnostic log এবং schema migration ledger
- Read-only System Health panel: database integrity, foreign-key check, migration history, disk space, সর্বশেষ backup time ও record count

**Google Drive সুবিধাটি Backup/Restore; এটি একাধিক কম্পিউটারের Live Sync নয়।** প্রতিটি কম্পিউটারের নিজস্ব local database থাকে। প্রয়োজনে Drive backup অন্য কম্পিউটারে Restore করা যায়।

## Admin Sign-In ও Offline ব্যবহার

- প্রথমবার Admin Sign-In করতে Internet connection এবং অনুমোদিত Google account প্রয়োজন।
- সফল Sign-In-এর পর যাচাইকৃত Google subject ID ও email Windows DPAPI-সুরক্ষিত local session-এ রাখা হয়।
- অ্যাপ বন্ধ করে আবার চালু করলেও এবং সাময়িক Internet না থাকলেও session বজায় থাকে। Session স্বয়ংক্রিয়ভাবে expire হয় না।
- CCMS-এর **Logout** বাটনে চাপলে local session মুছে যায়। এরপর পরেরবার চালু করতে online Google Sign-In লাগবে।
- Local session-এ Google password বা Google OAuth access/refresh token রাখা হয় না।
- Session বর্তমান Windows user profile-এর সঙ্গে যুক্ত। একই unlocked Windows account ব্যবহার করতে পারলে অন্য কেউও CCMS খুলতে পারে; Shared PC-তে কাজ শেষে Logout করুন।

## Google Drive Backup সেটআপ

Google Drive Backup, Admin Sign-In থেকে আলাদাভাবে configure করতে হয়।

1. অনুমোদিত Google Admin account দিয়ে CCMS-এ Sign-In করুন।
2. **Settings → Backup** (Backup Settings) খুলুন।
3. Google Desktop OAuth client দিয়ে Google Drive Connect ও authorize করুন।
4. Settings-এ প্রদর্শিত connected Drive account যাচাই করুন।

গুরুত্বপূর্ণ local data পরিবর্তন হলে backup queue-তে যোগ হয়। Drive connected এবং Internet চালু থাকলে CCMS backup upload করে। Internet না থাকলে বা upload ব্যর্থ হলে pending backup queue-তে থাকে; অ্যাপ চালু এবং Drive connected থাকা অবস্থায় পরে স্বয়ংক্রিয়ভাবে retry হয়। অ্যাপ চালুর সময়ও backup attempt করা হয়।

**নিরাপত্তা:** Drive backup client-side encrypted নয়। Connected Google Drive account-এ যাদের access আছে, তারা backup-এর তথ্য পড়তে পারে। Google account এবং Windows user account নিরাপদ রাখুন।

### Google OAuth Configuration

Google Desktop OAuth client JSON ফাইলটি এখানে রাখতে হবে:

```text
%APPDATA%\\CCMS\\google_oauth_client.json
```

Admin Sign-In এবং Drive Backup আলাদা authorization scope ব্যবহার করে। OAuth client configuration গোপন রাখুন এবং GitHub-এ commit করবেন না।

## ডেটা কোথায় থাকে ও Backup নিরাপত্তা

CCMS-এর local application data থাকে:

```text
%APPDATA%\\CCMS
```

এই folder-এ SQLite database, backup, log, শিক্ষার্থীর ছবি এবং সুরক্ষিত local Admin session file থাকে।

- Update বা অন্য কম্পিউটারে স্থানান্তরের আগে অ্যাপের ভেতর থেকে সম্পূর্ণ backup নিন।
- গুরুত্বপূর্ণ backup-এর আলাদা কপি রাখুন।
- Update করার সময় application-data folder মুছবেন না।
- বাস্তব database, backup, log, OAuth client file, session file বা শিক্ষার্থীর ছবি GitHub-এ commit করবেন না।
- Development ও test-এ synthetic data ব্যবহার করুন।

## Source থেকে চালানো

### প্রয়োজনীয়তা

- Windows 10/11, 64-bit
- Python 3.13 x64
- `requirements.txt`-এ থাকা dependency

PowerShell-এ project folder খুলে চালান:

```powershell
py -3.13 -m venv .venv
.venv\\Scripts\\Activate.ps1
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
python main.py
```

Windows-এ বিকল্পভাবে `run_windows.bat` চালানো যায়।

## Windows Installer Build

1. `build_exe.bat` চালিয়ে PyInstaller application folder তৈরি করুন।
2. Inno Setup 6 অথবা 7 ইনস্টল করুন।
3. `build_setup.bat` চালিয়ে `installer_output/CCMS_Setup.exe` তৈরি করুন।

Build script PyPI থেকে package download করতে পারে। Installer বিতরণের আগে dependency ও build output যাচাই করুন। Prebuilt installer পেতে Releases পেজ ব্যবহার করুন।

## গোপনীয়তা, নিরাপত্তা ও ব্যবহারসংক্রান্ত নোট

Database-এ ব্যক্তিগত তথ্য, শিক্ষার্থীর ছবি, অভিভাবকের যোগাযোগের তথ্য এবং পেমেন্ট রেকর্ড থাকতে পারে। এসব তথ্য যে Windows account ও Google Drive account-এ রাখা হয়, সেগুলোর access সীমিত রাখুন।

এই সফটওয়্যার এখনো স্বাধীন security audit-এর মধ্য দিয়ে যায়নি। Production-এ ব্যবহারের আগে test database-এর copy দিয়ে upgrade, backup ও restore পরীক্ষা করুন। System Health panel শুধু তথ্য দেখায়; এটি স্বয়ংক্রিয়ভাবে data repair করে না।

## পরীক্ষা

Automated checks নির্বাচিত source, release-sanity, session এবং backup workflow পরীক্ষা করে। এগুলো target Windows computer-এ হাতে-কলমে পরীক্ষার বিকল্প নয়। Production-এ ব্যবহারের আগে নিরাপদ test database দিয়ে GUI, printing, WhatsApp handoff, installer upgrade এবং বাস্তব backup/restore পরীক্ষা করুন।

## ডকুমেন্টেশন

- [English README](README.md)
- [Changelog](CHANGELOG.md)
- [Contributing guide](CONTRIBUTING.md)
- [Security policy](SECURITY.md)
- [Google Drive setup notes](docs/GOOGLE_DRIVE_SETUP.md)

## অবদান

Bug fix ও উন্নয়নে অবদান স্বাগত। `CONTRIBUTING.md` পড়ুন এবং test-এ synthetic data ব্যবহার করুন। Security issue জানানোর নিয়ম `SECURITY.md`-এ আছে।

## লাইসেন্স

CCMS MIT License-এর অধীনে প্রকাশিত। বিস্তারিত `LICENSE` ফাইলে।

---

**Maintainer/publisher metadata in the application:** Satu Kumar Bala.

Bug, feature request বা উন্নয়নের প্রস্তাব জানাতে [Issue খুলুন](https://github.com/satubala/ccms/issues)।
