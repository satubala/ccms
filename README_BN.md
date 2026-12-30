# CCMS — Coaching Center Management Software

[![সর্বশেষ রিলিজ](https://img.shields.io/github/v/release/satubala/ccms?display_name=tag)](https://github.com/satubala/ccms/releases/latest)
[![MIT License](https://img.shields.io/badge/License-MIT-blue.svg)](LICENSE)

**এক জায়গায় পরিচালনা করুন কোচিং সেন্টারের প্রতিদিনের প্রশাসনিক কাজ।** CCMS-এ শিক্ষার্থীর তথ্য, উপস্থিতি, ফি সংগ্রহ, পেমেন্টের ইতিহাস, বকেয়া হিসাব, প্রিন্টযোগ্য রসিদ এবং ডেটা ব্যাকআপ—সবকিছু একটি offline-first Windows desktop application-এ একত্র করা হয়েছে।

কোচিং সেন্টারের দৈনন্দিন কাজ সহজভাবে পরিচালনার জন্য তৈরি CCMS-এর মূল ডেটাবেস কম্পিউটারেই সংরক্ষিত থাকে। প্রয়োজনে Google Drive-এ backup নিয়ে অন্য কম্পিউটারে data restore করা যায়।

> **প্ল্যাটফর্ম:** Windows 10/11 (64-bit) · **বর্তমান সংস্করণ:** [v5.2.0](https://github.com/satubala/ccms/releases/tag/v5.2.0) · **লাইসেন্স:** MIT

---

## এক নজরে CCMS

| | |
| --- | --- |
| **যে কাজগুলো পরিচালনা করে** | শিক্ষার্থী, উপস্থিতি, ফি, পেমেন্ট, বকেয়া ও রসিদ |
| **ডেটা সংরক্ষণ** | স্থানীয় SQLite database |
| **Backup সুবিধা** | Local database/full backup এবং ঐচ্ছিক Google Drive backup |
| **Sign-in** | যাচাইকৃত Google administrator sign-in |
| **Interface** | বাংলা desktop interface; Light, Dark ও System theme |
| **প্রযুক্তি** | Python 3.13, PySide6 ও SQLite |

## CCMS-এর স্ক্রিনশট

নিচের ছবিগুলো CCMS-এর বাংলা interface থেকে নেওয়া।

| Dashboard | শিক্ষার্থী ব্যবস্থাপনা |
| --- | --- |
| ![CCMS dashboard](docs/dashboard.png) | ![Student management](docs/student-management.png) |

| ফি সংগ্রহ | লেনদেন ও রসিদ |
| --- | --- |
| ![Fee collection](docs/fee-collection.png) | ![Transactions and receipts](docs/transaction-and-receipt.png) |

| বকেয়া ফি |
| --- |
| ![Outstanding fees](docs/due-fees-management.png) |

## CCMS দিয়ে যা যা করতে পারবেন

### শিক্ষার্থী ও একাডেমিক ব্যবস্থাপনা

- শিক্ষার্থীর প্রোফাইল ও ছবি সংরক্ষণ এবং পরিচালনা।
- শ্রেণি, শিফট, ব্যাচ ও রোল আলাদা তথ্য হিসেবে রাখা।
- একই শ্রেণির অধীনে একাধিক ব্যাচ নির্ধারণ।
- শ্রেণি → শিফট → ব্যাচ → সংখ্যাগত রোল → নাম অনুযায়ী শিক্ষার্থীর তালিকা সাজানো।
- Active তালিকা থেকে সরানো রেকর্ড Recycle Bin workflow-এর মাধ্যমে পরিচালনা।

### উপস্থিতি ব্যবস্থাপনা

- তারিখ অনুযায়ী শিক্ষার্থীর উপস্থিতি নথিভুক্ত ও পর্যালোচনা।
- উপস্থিতির রেকর্ড সংশ্লিষ্ট শিক্ষার্থীর প্রোফাইলের সঙ্গে সংযুক্ত রাখা।

### ফি সংগ্রহ ও আর্থিক হিসাব

- একটি payment-এ একাধিক খাতের ফি সংগ্রহ।
- ভর্তি ফি, মাসিক বেতন, বকেয়া, পরীক্ষার ফি ও অন্যান্য ফি আলাদা line item হিসেবে সংরক্ষণ।
- মাসিক ফি নির্দিষ্ট মাসে বরাদ্দ করা।
- বকেয়া ও অন্যান্য ফি খাতের পৃথক হিসাব রাখা।
- Payment history ও outstanding balance পর্যালোচনা।
- Itemized monthly allocation এবং সমর্থিত পুরোনো monthly-payment record—উভয় ধরনের তথ্য ধরে মাসিক বকেয়া হিসাব।

### রসিদ, প্রিন্ট ও ডেটা Export

- A4 পাতায় দুই কপির রসিদ তৈরি: শিক্ষার্থী/অভিভাবকের জন্য একটি এবং অফিসের জন্য একটি।
- রসিদে ফি-এর বিস্তারিত বিবরণ ও কথায় টাকার পরিমাণ দেখানো।
- তৈরি করা রসিদ PDF হিসেবে সংরক্ষণ।
- মাঝখানে হালকা **PAID** watermark-সহ print-friendly রসিদ।
- রসিদে কোচিং সেন্টারের পরিচিতি যোগ করা: লোগো, প্রতিষ্ঠানের নাম, প্রতিষ্ঠার বছর, ঠিকানা, যোগাযোগের ফোন ও প্রধানের নাম। কোনো তথ্য সেট না থাকলে তা রসিদে দেখানো হয় না।
- শিক্ষার্থী ও লেনদেনের তথ্য CSV, Excel এবং PDF-এ Export।
- System browser ব্যবহার করে WhatsApp-এর মাধ্যমে payment message share।

### Backup, Restore ও ডেটা পুনরুদ্ধার

- যাচাইকৃত SQLite database backup তৈরি।
- Database, শিক্ষার্থীর ছবি ও সংরক্ষিত receipt PDF-সহ সম্পূর্ণ ZIP backup তৈরি।
- Database অথবা full backup Restore; Restore-এর আগে validation ও safety copy তৈরি।
- ঐচ্ছিক Google Drive backup এবং একই Google account ব্যবহার করে অন্য PC-তে Restore।
- Database-এ গুরুত্বপূর্ণ পরিবর্তনের পর cloud backup queue-তে যোগ করা এবং CCMS চালু ও Drive connected থাকা অবস্থায় pending backup retry।

**গুরুত্বপূর্ণ:** Google Drive সুবিধাটি backup ও restore-এর জন্য; একাধিক কম্পিউটারের মধ্যে live data synchronization নয়। Drive backup client-side encrypted নয়। Connected Google Drive account-এ প্রবেশাধিকার থাকা ব্যক্তি backup-এর তথ্য দেখতে পারেন।

### Sign-in, Settings ও রক্ষণাবেক্ষণ

- Google OpenID Connect-এর মাধ্যমে administrator account যাচাই।
- Windows DPAPI-সুরক্ষিত persistent local administrator session।
- Light, Dark ও System theme নির্বাচন।
- Settings থেকে GitHub-এর নতুন release check এবং ঐচ্ছিক startup check।
- Official installer download ও SHA-256 hash verification।
- Rotating diagnostic log এবং schema migration ledger।
- Read-only System Health panel-এ database integrity, foreign-key check, migration history, disk space, সর্বশেষ backup time এবং record count দেখা।

System Health panel শুধু diagnostic তথ্য দেখায়; এটি স্বয়ংক্রিয়ভাবে ডেটা repair করে না।

## প্রতিদিনের সাধারণ কাজের ধাপ

1. **শিক্ষার্থী নিবন্ধন করুন** এবং শ্রেণি, শিফট, ব্যাচ, রোল ও যোগাযোগের তথ্য যোগ করুন।
2. **উপস্থিতি নথিভুক্ত করুন** প্রতিদিনের নিয়মিত কাজের অংশ হিসেবে।
3. **ফি সংগ্রহ করুন** প্রয়োজনীয় ফি খাত নির্বাচন করে; মাসিক ফি হলে নির্দিষ্ট মাসে বরাদ্দ করুন।
4. **লেনদেন ও বকেয়া দেখুন** পেমেন্টের ইতিহাস এবং বাকি হিসাব পর্যালোচনা করতে।
5. **রসিদ তৈরি করুন** শিক্ষার্থী/অভিভাবক ও অফিসের জন্য।
6. **নিয়মিত Backup নিন** যাতে কম্পিউটার পরিবর্তন বা সমস্যার ক্ষেত্রে ডেটা পুনরুদ্ধার করা যায়।

## Download ও Install

CCMS ব্যবহারের জন্য official Windows installer ব্যবহার করাই সুপারিশ করা হয়।

1. [CCMS Releases page](https://github.com/satubala/ccms/releases) খুলুন।
2. সর্বশেষ Release নির্বাচন করুন।
3. Release-এর **Assets** অংশ থেকে `CCMS_Setup.exe` ডাউনলোড করুন।
4. Installer চালিয়ে Windows-এর নির্দেশনা অনুসরণ করুন।

Release-এ installer যুক্ত না থাকলে [Windows installer workflow](https://github.com/satubala/ccms/actions/workflows/build-windows.yml) দেখুন। সফল workflow run-এর **Artifacts** অংশে `CCMS-Windows-Installer` ZIP পাওয়া যেতে পারে। ZIP Extract করে `CCMS_Setup.exe` চালান।

> শুধু এই repository-এর official GitHub Releases বা Actions artifacts থেকে installer ডাউনলোড করুন। Update করার আগে CCMS-এর ভেতর থেকে backup নিন। **Update করার সময় CCMS application-data folder মুছবেন না।**

## ডেটা কোথায় থাকে এবং Backup-এর পরামর্শ

CCMS-এর local application data সংরক্ষিত হয়:

```text
%APPDATA%\CCMS
```

এই folder-এ SQLite database, backup, diagnostic log, শিক্ষার্থীর ছবি, তৈরি করা receipt PDF (`receipts` folder) এবং প্রয়োজনীয় application file থাকে।

- Update করার আগে সম্পূর্ণ backup নিন।
- গুরুত্বপূর্ণ backup-এর আলাদা copy নিরাপদ স্থানে রাখুন।
- Upgrade-এর সময় application-data folder মুছবেন না।
- গুরুত্বপূর্ণ ডেটার ওপর নির্ভর করার আগে backup copy দিয়ে Restore প্রক্রিয়া পরীক্ষা করুন।

### Google Drive Backup Setup

Google Drive backup, administrator sign-in থেকে আলাদা। Official Windows installer-এ প্রয়োজনীয় Google Desktop OAuth client configuration অন্তর্ভুক্ত থাকে। তাই official installer ব্যবহারকারীদের Google Cloud project তৈরি বা OAuth JSON file হাতে কপি করার প্রয়োজন নেই।

1. CCMS-এর **Settings → Backup** খুলুন।
2. Google Drive connect করে Google authorization সম্পন্ন করুন।
3. প্রদর্শিত Google account সঠিক কি না যাচাই করুন।

Source/developer build-এর ক্ষেত্রে [Google Drive setup guide](docs/GOOGLE_DRIVE_SETUP.md)-এর maintainer configuration নির্দেশনা অনুসরণ করুন। Sign-in ও Drive authorization-এর scope এবং token storage আলাদা।

### অন্য কম্পিউটারে CCMS স্থানান্তর

পুরোনো PC পরিবর্তন বা Windows reset করার আগে Full Backup তৈরি করুন এবং সর্বশেষ backup সম্পন্ন হয়েছে কি না নিশ্চিত করুন। Full Backup-এ database, শিক্ষার্থীর ছবি এবং সংরক্ষিত receipt PDF থাকে।

Google Drive ব্যবহার করে নতুন PC-তে Restore করতে:

1. Official installer দিয়ে CCMS install করুন।
2. Admin Login screen-এ **Google Drive থেকে পুরোনো ডেটা Restore** নির্বাচন করুন।
3. যে Google account-এ backup রাখা আছে, সেই একই account দিয়ে sign in করে প্রয়োজনীয় access অনুমোদন করুন।
4. CCMS backup download, validation ও restore সম্পন্ন করা পর্যন্ত অপেক্ষা করুন। নির্দেশনা এলে app restart করুন।
5. ওই database-এর সঙ্গে যুক্ত Google account দিয়ে sign in করুন।

Persistent local sign-in session পুরোনো Windows user profile-এর সঙ্গে যুক্ত থাকে; backup-এর সঙ্গে এটি স্থানান্তরিত হয় না। নতুন PC বা Windows account-এ আবার Google sign-in করতে হতে পারে। Drive restore-এর বিস্তারিত ধাপ ও সীমাবদ্ধতার জন্য [Google Drive setup guide](docs/GOOGLE_DRIVE_SETUP.md) দেখুন।

### সাধারণ সমস্যা ও করণীয়

- **Google sign-in সম্পন্ন হচ্ছে না:** Internet connection এবং Windows-এর date/time পরীক্ষা করে আবার চেষ্টা করুন। প্রথমবার administrator verification-এর জন্য internet প্রয়োজন।
- **Google Drive connect বা upload হচ্ছে না:** সঠিক Google account ব্যবহার করছেন কি না এবং account authorization সম্পন্ন হয়েছে কি না যাচাই করুন। Internet connection পরীক্ষা করুন এবং pending backup retry হওয়ার জন্য CCMS চালু রাখুন। Cloud backup-এর ওপর নির্ভর করার আগে System Health-এ সর্বশেষ backup time দেখুন।
- **Backup পাওয়া যাচ্ছে না বা পুরোনো:** Queue-তে থাকা backup upload হয়েছে ধরে নেবেন না। CCMS চালু রেখে Drive connected রাখুন এবং নতুন সফল backup দেখা যাচ্ছে কি না নিশ্চিত করুন।
- **নতুন PC-তে Restore করতে হবে:** CCMS backup রাখা হয়েছে যে Google account-এ, সেই একই account ব্যবহার করুন। পুরোনো PC-এর Windows session-কে recovery credential হিসেবে ব্যবহার করার চেষ্টা করবেন না।
- **Update-এর পর CCMS অস্বাভাবিক আচরণ করছে:** CCMS বন্ধ করুন এবং সম্পূর্ণ `%APPDATA%\CCMS` folder সংরক্ষণ করুন। Database file মুছবেন বা overwrite করবেন না। Folder-এর একটি copy রেখে app version ও সমস্যার বিবরণসহ maintainer-এর সঙ্গে যোগাযোগ করুন। Public issue-তে বাস্তব শিক্ষার্থীর তথ্য পাঠাবেন না।

ডেটা পুনরুদ্ধারের প্রয়োজন হলে আরও পরিবর্তন করার আগে মূল data folder এবং সব backup অক্ষত রাখুন। SQLite database file হাতে করে বদলানোর বদলে CCMS-এর Restore সুবিধা দিয়ে পরিচিত ভালো backup restore করুন।

## Administrator Sign-in

Administrator account যাচাই ও link করার জন্য CCMS Google OpenID Connect ব্যবহার করে। প্রথম sign-in-এর সময় internet connection প্রয়োজন। সফল verification-এর পর একই Windows user-এর জন্য Windows DPAPI-সুরক্ষিত local session সংরক্ষিত হয়। ফলে সাময়িক internet outage হলেও একই user CCMS আবার খুলতে পারেন। এটি আলাদা offline-password login নয়।

Google Sign-In চালুর আগের database হলে account link করার সময় ownership যাচাইয়ের জন্য একবার পুরোনো administrator credential চাওয়া হতে পারে। Upgrade-এর আগে database backup নিন এবং অ্যাপের migration নির্দেশনা অনুসরণ করুন।

Persistent session বর্তমান Windows user profile-এর সঙ্গে যুক্ত। একই unlocked Windows account ব্যবহার করতে পারলে অন্য কেউও CCMS খুলতে পারে। Shared computer-এ কাজ শেষে sign out করুন এবং Windows account সুরক্ষিত রাখুন।

## Source থেকে চালানো

### প্রয়োজনীয়তা

- Windows 10/11, 64-bit
- Python 3.13, 64-bit
- `requirements.txt`-এ থাকা package

### Setup

Project folder-এ PowerShell খুলে চালান:

```powershell
py -3.13 -m venv .venv
.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
python main.py
```

Windows-এ বিকল্পভাবে `run_windows.bat` চালাতে পারেন।

## Windows Installer Build

নিজে application build করতে:

1. `build_exe.bat` চালিয়ে PyInstaller application folder তৈরি করুন।
2. Inno Setup 6 অথবা 7 ইনস্টল করুন।
3. `build_setup.bat` চালিয়ে `installer_output/CCMS_Setup.exe` তৈরি করুন।

Build script PyPI থেকে package download করতে পারে। Installer বিতরণের আগে dependency version ও build output যাচাই করুন। Repository-এর source files-এর মধ্যে prebuilt executable রাখা নেই।

## Testing ও Project Status

Repository-তে GitHub Actions ব্যবহার করে application এবং backup-সংক্রান্ত code পরীক্ষা করা হয়। সর্বশেষ নথিভুক্ত cloud-backup test run সফলভাবে শেষ হয়েছে। এতে Python compilation এবং সাতটি automated test অন্তর্ভুক্ত ছিল। পরীক্ষাগুলোতে archive restore, database/শিক্ষার্থীর ছবি/রসিদ পুনরুদ্ধার, path-traversal rejection, archive stream cleanup, Google identity verification এবং persistent-session behavior যাচাই করা হয়েছে।

- [Cloud backup tests](https://github.com/satubala/ccms/actions/runs/52550970744)
- [Windows release build](https://github.com/satubala/ccms/actions/runs/52550970844)

Automated test সফল হওয়া মানেই সব Windows কম্পিউটারে পরীক্ষা সম্পন্ন—এমন নয়। বাস্তব ব্যবহারের আগে installer, GUI workflow, printing, WhatsApp handoff, backup ও restore এবং পুরোনো database-এর copy দিয়ে upgrade পরীক্ষা করুন। সফটওয়্যারটি এখনো স্বাধীন security audit-এর মধ্য দিয়ে যায়নি।

## গোপনীয়তা ও নিরাপত্তা

CCMS database-এ ব্যক্তিগত তথ্য, শিক্ষার্থীর ছবি, অভিভাবকের যোগাযোগের তথ্য এবং payment record থাকতে পারে।

- বাস্তব database, backup, log, recovery file, OAuth client secret বা শিক্ষার্থীর ছবি GitHub-এ commit করবেন না।
- Development ও testing-এর জন্য synthetic (কৃত্রিম) data ব্যবহার করুন।
- Backup ও recovery material নিরাপদে রাখুন এবং শুধু নির্ধারিত administrator-এর সঙ্গে share করুন।
- Security concern জানানোর আগে [Security Policy](SECURITY.md) পড়ুন।

## ডকুমেন্টেশন ও সহায়তা

- [English README](README.md)
- [Google Drive setup guide](docs/GOOGLE_DRIVE_SETUP.md)
- [Changelog](CHANGELOG.md)
- [Contributing guide](CONTRIBUTING.md)
- [Security policy](SECURITY.md)
- [GitHub Issues — Bug report ও feature request](https://github.com/satubala/ccms/issues)

## লাইসেন্স

CCMS [MIT License](LICENSE)-এর অধীনে প্রকাশিত।

---

**Maintainer / Publisher:** Satu Kumar Bala

Bug report, feature request বা উন্নয়নের প্রস্তাব জানাতে [GitHub Issue খুলুন](https://github.com/satubala/ccms/issues)।
