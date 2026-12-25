# CCMS Ultimate v5.0.0 — Next Generation Edition

## প্রধান পরিবর্তন
- Application version 5.0.0-এ উন্নীত।
- `schema_migrations` টেবিল যোগ করে release/migration history রাখা হয়।
- Settings-এ System Health panel যোগ: SQLite integrity, foreign-key consistency, migration ledger count, disk free space, latest database backup এবং গুরুত্বপূর্ণ record counts।
- System Health panel read-only; এটি কোনো repair বা data mutation করে না।
- বিদ্যমান শিক্ষার্থী, উপস্থিতি, ফি, পেমেন্ট, রিসিট, রিপোর্ট, WhatsApp, Recycle Bin, Admin Recovery, theme এবং backup/restore workflow বজায় রাখা হয়েছে।
- Installer version 5.0.0-এ হালনাগাদ।

## ডেটা নিরাপত্তা
- প্রথমবার v5.0.0 চালুর আগে Settings থেকে সম্পূর্ণ ZIP Backup নিন।
- ডেটাবেসের অবস্থান `%APPDATA%\\CCMS\\ccms.db`; ছবি ও backup-এর অবস্থান অপরিবর্তিত।
- v5.0.0-এর migration ledger নতুন table যোগ করে; existing business records মুছে ফেলে না।
- System Health রিপোর্টে স্থানীয় database path ও record counts দেখা যায়; স্ক্রিনশট/রিপোর্ট শেয়ার করার আগে ব্যক্তিগত তথ্য যাচাই করুন।

## যাচাই
- Python syntax compilation যাচাই করা হয়েছে।
- ZIP archive integrity যাচাই করা হয়েছে।
- Windows GUI, EXE/Installer, printing, WhatsApp এবং বাস্তব backup/restore পরীক্ষা Windows পরিবেশে করতে হবে।
