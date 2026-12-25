# CCMS Ultimate v4.4.0 — Hybrid Modernization & Reliability

## প্রধান পরিবর্তন
- বিদ্যমান শিক্ষার্থী, উপস্থিতি, ফি, পেমেন্ট, রিসিট, রিপোর্ট, WhatsApp, রিসাইকেল বিন এবং Admin Recovery workflow বজায় রাখা হয়েছে।
- অ্যাপ্লিকেশনের সংস্করণ তথ্য settings টেবিলে সংরক্ষণ/আপডেট হয়; বিদ্যমান ব্যবসায়িক টেবিলের schema পরিবর্তন করা হয়নি।
- `%APPDATA%\CCMS\logs\ccms.log`-এ rotating diagnostic log যোগ হয়েছে (সর্বোচ্চ ২ MB করে, ৫টি পুরোনো log রাখা হয়)।
- SQLite connection-এ temporary storage memory-তে রাখার সেটিং যোগ হয়েছে; foreign key, busy timeout ও WAL-ভিত্তিক বিদ্যমান আচরণ বজায় আছে।
- Restore workflow এখন incoming database staging করে integrity check করে, live database replace করার আগে safety backup নেয় এবং restore failure হলে safety copy ফিরিয়ে আনার চেষ্টা করে।
- Restore event Activity History-তে রেকর্ড হয়।
- Installer version 4.4.0-এ হালনাগাদ।

## ডেটা নিরাপত্তা
- প্রথমবার আপগ্রেডের আগে Settings থেকে Backup নিন।
- ডেটাবেসের অবস্থান `%APPDATA%\CCMS\ccms.db`; ছবি ও backup-এর পুরোনো অবস্থান অপরিবর্তিত।
- লগে diagnostic তথ্য থাকতে পারে; সহায়তা চাইলে শেয়ার করার আগে ব্যক্তিগত তথ্য পরীক্ষা করুন।

## যাচাই
- Python syntax compilation যাচাই করা হয়েছে।
- Windows GUI, EXE/Installer, printing, WhatsApp এবং বাস্তব restore/rollback পরীক্ষা Windows পরিবেশে করতে হবে।
