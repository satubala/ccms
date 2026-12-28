# CCMS — Coaching Center Management Software

**সংস্করণ:** 5.1.5  
**প্ল্যাটফর্ম:** Windows 10/11 (64-bit)  
**প্রযুক্তি:** Python, PySide6, SQLite  
**ধরণ:** Offline-first Desktop Application

CCMS কোচিং সেন্টারের প্রশাসনিক কাজ পরিচালনার একটি ডেস্কটপ সফটওয়্যার। বর্তমান সোর্সে শিক্ষার্থী ব্যবস্থাপনা, উপস্থিতি, ফি ও পেমেন্ট, রসিদ, রিপোর্ট, WhatsApp-এ বার্তা শেয়ার এবং SQLite Backup/Restore সুবিধা রয়েছে।

## এই রিলিজের ফিচার

- শিক্ষার্থী ও শিক্ষার্থীর ছবি ব্যবস্থাপনা
- উপস্থিতি ব্যবস্থাপনা
- ফি, পেমেন্ট, বকেয়া ও রসিদ
- Dashboard, লেনদেন এবং Recycle Bin
- CSV, Excel ও PDF Export
- সিস্টেম ব্রাউজারের মাধ্যমে WhatsApp পেমেন্ট বার্তা শেয়ার
- SQLite Backup ও Restore; Restore-এর আগে safety copy এবং integrity check
- Google Drive-এ পূর্ণ Backup ও অন্য PC-তে Restore (এটি live multi-PC synchronization নয়)
- Google OpenID Connect-ভিত্তিক একমাত্র Admin Login; Local Password, Recovery Key বা USB Recovery Login নেই
- Light, Dark ও System theme
- Rotating diagnostic log
- Schema migration ledger
- Read-only System Health panel: database integrity, foreign-key check, migration history, disk space, সর্বশেষ backup time এবং record count

System Health শুধু তথ্য দেখায়; এটি স্বয়ংক্রিয়ভাবে ডেটা repair করে না। বাস্তব ব্যবহারের আগে Windows-এ সব workflow পরীক্ষা করুন।

## প্রয়োজনীয়তা

- Windows 10/11, 64-bit
- সোর্স থেকে চালানো/বিল্ড করার জন্য Python 3.13 x64
- `requirements.txt`-এ থাকা dependency
- Windows installer তৈরির জন্য Inno Setup 6 অথবা 7

## সোর্স থেকে চালানো

```powershell
py -3.13 -m venv .venv
.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
python main.py
```

Windows-এ বিকল্পভাবে `run_windows.bat` চালানো যায়।

## Windows Installer ডাউনলোড

Windows Installer GitHub Actions দিয়ে স্বয়ংক্রিয়ভাবে তৈরি হয়। [Build Windows installer](https://github.com/satubala/ccms/actions/workflows/build-windows.yml) পেজে গিয়ে সর্বশেষ সফল run খুলুন। **Artifacts** অংশ থেকে `CCMS-Windows-Installer` ZIP ডাউনলোড করে Extract করুন, তারপর `CCMS_Setup.exe` চালান। কোনো versioned GitHub Release প্রকাশিত থাকলে [Releases পেজ](https://github.com/satubala/ccms/releases) থেকেও Installer পাওয়া যাবে।

## নিজে Build করতে চাইলে

1. `build_exe.bat` চালিয়ে PyInstaller application folder তৈরি করুন।
2. Inno Setup 6 অথবা 7 ইনস্টল করুন।
3. `build_setup.bat` চালিয়ে `installer_output/CCMS_Setup.exe` তৈরি করুন।

Build script PyPI থেকে package download করতে পারে। Installer বিতরণের আগে dependency এবং build output যাচাই করুন।

## ডেটা কোথায় থাকে ও Backup

CCMS-এর local application data থাকে:

```text
%APPDATA%\CCMS
```

এখানে SQLite database, backup, log এবং শিক্ষার্থীর ছবি সংরক্ষিত হয়। পুরোনো installation upgrade করার আগে অ্যাপের ভেতর থেকে সম্পূর্ণ backup নিন এবং আলাদা নিরাপদ স্থানে রাখুন। আপডেটের সময় application-data folder মুছবেন না।

**গুরুত্বপূর্ণ:** এটি offline-first এবং প্রতি কম্পিউটারভিত্তিক অ্যাপ। বর্তমান রিলিজে একাধিক কম্পিউটারের live synchronization বা cloud backup নেই।

## Admin Login\n\nCCMS চালু করতে প্রতিবার অনলাইনে অনুমোদিত Google Account দিয়ে Sign in করতে হবে। Offline Login বা Local Password fallback নেই। Google-এর signed ID token-এর issuer, audience, expiry ও nonce যাচাই করা হয়; email নয়, স্থায়ী Google subject ID দিয়ে Admin account bind করা হয়।\n\nপুরোনো installation-এ প্রথম Google linking-এর সময় একবার আগের Admin username/password দিয়ে ownership যাচাই করতে হবে। সফল হলে database থেকে পুরোনো password ও recovery hash মুছে ফেলা হয় এবং `%APPDATA%\\CCMS`-এর default recovery files সরানো হয়। Upgrade-এর আগে আলাদা backup রাখুন।\n\n## গোপনীয়তা ও নিরাপত্তা

Database-এ ব্যক্তিগত তথ্য, শিক্ষার্থীর ছবি, অভিভাবকের যোগাযোগের তথ্য এবং পেমেন্ট রেকর্ড থাকতে পারে। বাস্তব database, backup, log, recovery file বা শিক্ষার্থীর ছবি GitHub-এ commit করবেন না। Test-এর জন্য কৃত্রিম (synthetic) data ব্যবহার করুন। Recovery material নিরাপদে রাখুন।

এই সফটওয়্যার এখনো স্বাধীন security audit-এর মধ্য দিয়ে যায়নি। বাস্তব তথ্য ব্যবহারের আগে source review করুন এবং production-এর বাইরে পরীক্ষা করুন।

## পরীক্ষার অবস্থা

GitHub Actions স্বয়ংক্রিয়ভাবে Windows Installer তৈরি করে এবং release-preparation ও database sanity test চালায়। CI সফল হলেও Windows কম্পিউটারে হাতে-কলমে পরীক্ষা জরুরি:

- GUI workflow ও accessibility
- PyInstaller EXE এবং Inno Setup installer
- Printing ও print preview
- WhatsApp handoff
- বাস্তব Backup, Restore ও recovery
- পুরোনো database-এর copy দিয়ে upgrade

পুরোনো সংস্করণের বাংলা release notes: `CHANGELOG_v5.0.0_BN.md`। ইংরেজি নির্দেশনার জন্য `README.md` দেখুন।

## অবদান

Bug fix ও উন্নয়নে অবদান স্বাগত। `CONTRIBUTING.md` পড়ুন এবং test-এ synthetic data ব্যবহার করুন। Security issue জানানোর নিয়ম `SECURITY.md`-এ আছে।

## লাইসেন্স

CCMS MIT License-এর অধীনে প্রকাশিত। বিস্তারিত `LICENSE` ফাইলে।


## Google Login Session ও Drive Auto Backup

- প্রথমবার Admin Google Sign-In করতে ইন্টারনেট লাগবে।
- সফল Login-এর পর Windows DPAPI দিয়ে সুরক্ষিত local session থাকবে। অ্যাপ বন্ধ/চালু বা সাময়িক Internet বিচ্ছিন্ন হলেও Logout হবে না।
- Session-এর মেয়াদ স্বয়ংক্রিয়ভাবে শেষ হবে না। অ্যাপের **Logout** বাটনে চাপলে session মুছে যাবে; পরেরবার অনলাইনে Google Sign-In লাগবে।
- Google password বা OAuth access/refresh token এই session ফাইলে রাখা হয় না।
- একই Windows user account ব্যবহার করতে পারলে অন্য কেউও CCMS খুলতে পারে। Shared PC-তে কাজ শেষে Logout করুন।
- Google Drive Backup-এর account আলাদাভাবে **Settings → Backup** থেকে Connect করতে হবে। সেখানে কোন Drive account যুক্ত আছে তা দেখা যাবে।
- শিক্ষার্থী, পেমেন্ট, উপস্থিতি ও প্রাসঙ্গিক ডেটা পরিবর্তনে Backup queue হবে। Internet না থাকলে Pending থাকবে; অ্যাপ চালু এবং Drive যুক্ত থাকা অবস্থায় Internet ফিরলে স্বয়ংক্রিয় retry হবে।
- Drive backup client-side encrypted নয়; Drive account-এ প্রবেশাধিকার থাকলে backup data পড়া সম্ভব।

### Google OAuth Setup

Google Desktop OAuth client JSON ফাইলটি `%APPDATA%\\CCMS\\google_oauth_client.json` স্থানে রাখুন। Admin Sign-In এবং Drive Backup আলাদা authorization scope ব্যবহার করে।
