# CCMS Ultimate v4.3.0 — Admin Security & Recovery

- প্রথমবার চালু হলে Admin Username ও Password তৈরি করতে হবে।
- পরবর্তীবার চালুর সময় Admin Login প্রয়োজন।
- Password PBKDF2-HMAC-SHA256 দিয়ে salted hash আকারে সংরক্ষিত হয়।
- Recovery Key এবং USB Recovery JSON File তৈরি ও Export করার ব্যবস্থা যোগ হয়েছে।
- Forgot Password থেকে Recovery Key অথবা USB Recovery File দিয়ে Password reset করা যায়।
- Password reset করলে শিক্ষার্থী, পেমেন্ট, উপস্থিতি বা অন্যান্য ডেটা মুছে যায় না।
- Admin setup, login এবং password reset Activity History-তে রেকর্ড হয়।
- পুরোনো SQLite Database schema অপরিবর্তিত; নতুন তথ্য settings টেবিলে রাখা হয়।
