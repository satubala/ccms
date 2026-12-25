# CCMS — Coaching Center Management Software

**সংস্করণ:** 5.0.0  
**প্ল্যাটফর্ম:** Windows 10/11 (64-bit)  
**প্রযুক্তি:** Python, PySide6, SQLite  
**লাইসেন্স:** MIT

CCMS কোচিং সেন্টারের প্রশাসনিক কাজ পরিচালনার একটি offline-first ডেস্কটপ সফটওয়্যার।

## প্রধান ফিচার

- শিক্ষার্থী ও শিক্ষার্থীর ছবি ব্যবস্থাপনা
- উপস্থিতি ব্যবস্থাপনা
- ফি, পেমেন্ট, বকেয়া ও রসিদ
- Dashboard, লেনদেন এবং Recycle Bin
- CSV, Excel ও PDF Export
- সিস্টেম ব্রাউজারের মাধ্যমে WhatsApp পেমেন্ট বার্তা শেয়ার
- SQLite Backup ও Restore; Restore-এর আগে safety copy এবং integrity check
- Administrator recovery tools
- Light, Dark ও System theme
- Diagnostic log এবং schema migration history
- Read-only System Health diagnostics

System Health শুধু তথ্য দেখায়; এটি স্বয়ংক্রিয়ভাবে ডেটা repair করে না।

## প্রয়োজনীয়তা

- Windows 10/11, 64-bit
- সোর্স থেকে চালানো/বিল্ড করার জন্য Python 3.13 x64
- `requirements.txt`-এ থাকা dependency
- Installer তৈরির জন্য Inno Setup 6 অথবা 7

## সোর্স থেকে চালানো

```powershell
py -3.13 -m venv .venv
.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
python main.py
```

Windows-এ `run_windows.bat` ব্যবহার করা যেতে পারে।

## ডেটা ও Backup

CCMS-এর local application data থাকে `%APPDATA%\CCMS`-এ। এখানে SQLite database, backup, log এবং শিক্ষার্থীর ছবি থাকতে পারে। পুরোনো installation upgrade করার আগে অ্যাপের ভেতর থেকে সম্পূর্ণ backup নিন এবং আলাদা নিরাপদ স্থানে রাখুন।

**গুরুত্বপূর্ণ:** এটি offline-first এবং প্রতি কম্পিউটারভিত্তিক অ্যাপ। বর্তমান রিলিজে একাধিক কম্পিউটারের live synchronization বা cloud backup নেই।

## গোপনীয়তা ও নিরাপত্তা

Database-এ শিক্ষার্থীর নাম, ছবি, অভিভাবকের যোগাযোগের তথ্য এবং পেমেন্ট রেকর্ড থাকতে পারে। বাস্তব database, backup, log, recovery file, credential বা private key GitHub-এ commit করবেন না। Test-এর জন্য synthetic data ব্যবহার করুন।

এই সফটওয়্যার এখনো স্বাধীন security audit-এর মধ্য দিয়ে যায়নি। বাস্তব তথ্য ব্যবহারের আগে production-এর বাইরে পরীক্ষা করুন।

## পরীক্ষার অবস্থা

প্রাথমিক source syntax, packaging এবং SQLite schema sanity check করা হয়েছে। Windows GUI, installer, printing, WhatsApp handoff এবং বাস্তব Backup/Restore workflow আলাদাভাবে পরীক্ষা করতে হবে।

ইংরেজি নির্দেশনার জন্য [README.md](README.md) এবং release notes-এর জন্য [CHANGELOG.md](CHANGELOG.md) দেখুন।

## অবদান

উন্নয়নে অবদান স্বাগত। [CONTRIBUTING.md](CONTRIBUTING.md) ও [SECURITY.md](SECURITY.md) পড়ুন। Test-এ শুধু synthetic data ব্যবহার করুন।

## লাইসেন্স

CCMS MIT License-এর অধীনে প্রকাশিত। বিস্তারিত [LICENSE](LICENSE) ফাইলে।
