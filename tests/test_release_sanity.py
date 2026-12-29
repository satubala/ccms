import ast
import pathlib
import re
import sqlite3
import tempfile
import unittest
from unittest.mock import patch

import main

ROOT = pathlib.Path(__file__).resolve().parents[1]
SOURCE = ROOT / "main.py"


class ReleaseSanityTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.source = SOURCE.read_text(encoding="utf-8")
        cls.tree = ast.parse(cls.source)

    def test_version_is_520(self):
        match = re.search(r"^APP_VERSION\s*=\s*['\"]([^'\"]+)", self.source, re.M)
        self.assertIsNotNone(match)
        self.assertEqual(match.group(1), "5.2.0")

    def test_source_parses(self):
        compile(self.tree, str(SOURCE), "exec")

    def test_github_release_updater_and_preference_are_present(self):
        self.assertIn("https://api.github.com/repos/satubala/ccms/releases/latest", self.source)
        self.assertIn("auto_check_updates", self.source)
        self.assertIn("SHA-256", self.source)
        self.assertIn("CCMS_Setup.exe", self.source)

    def test_payment_dialog_table_rows_fit_input_widgets(self):
        payment_dialog = self.source.split("class PaymentDialog", 1)[1].split(
            "class StudentProfileDialog", 1
        )[0]
        self.assertIn("setDefaultSectionSize(56)", payment_dialog)
        self.assertIn("setRowHeight(row, 56)", payment_dialog)
        self.assertIn("month_input.setFixedSize(160, 40)", payment_dialog)
        self.assertIn("amount_input.setFixedHeight(40)", payment_dialog)

    def test_receipt_preview_forces_light_paper_in_dark_mode(self):
        self.assertIn('name="color-scheme" content="light"', self.source)
        self.assertIn("color-scheme:light", self.source)
        self.assertIn("QPrintPreviewDialog { background: #f0f0f0", self.source)
        self.assertIn("QTextBrowser { background: #ffffff", self.source)

    def test_windows_installer_uses_application_version(self):
        workflow = (ROOT / ".github" / "workflows" / "windows-release.yml").read_text(
            encoding="utf-8"
        )
        self.assertIn('"/DMyAppVersion=$appVersion"', workflow)
        self.assertIn('Pattern "^APP_VERSION', workflow)

    def test_student_shift_and_payment_items_schema(self):
        self.assertIn("shift TEXT DEFAULT ''", self.source)
        self.assertIn("CREATE TABLE IF NOT EXISTS payment_items", self.source)
        self.assertIn("def amount_in_words_bengali", self.source)

    def test_amount_in_words_bengali(self):
        self.assertEqual(main.amount_in_words_bengali(0), "শূন্য টাকা মাত্র")
        self.assertEqual(main.amount_in_words_bengali(1250), "এক হাজার দুইশ পঞ্চাশ টাকা মাত্র")

    def test_receipt_branding_and_optional_center_identity_fields(self):
        self.assertIn("PAID", self.source)
        self.assertIn("established_year", self.source)
        self.assertIn("center_address", self.source)
        self.assertIn("center_phone", self.source)
        self.assertIn("center_logo_path", self.source)
        self.assertIn("def choose_center_logo", self.source)

    def test_schema_executes_in_sqlite(self):
        schema_node = next(
            node.value for node in self.tree.body
            if isinstance(node, ast.Assign)
            and any(isinstance(target, ast.Name) and target.id == "SCHEMA"
                    for target in node.targets)
        )
        schema = ast.literal_eval(schema_node)
        connection = sqlite3.connect(":memory:")
        try:
            connection.executescript(schema)
            tables = {
                row[0] for row in connection.execute(
                    "SELECT name FROM sqlite_master WHERE type='table'"
                )
            }
            self.assertTrue({"students", "payments", "attendance",
                             "payment_allocations", "payment_items", "settings",
                             "schema_migrations", "audit_events"}.issubset(tables))
        finally:
            connection.close()


class BackupTests(unittest.TestCase):
    def setUp(self):
        self.temp_dir = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp_dir.cleanup)
        self.root = pathlib.Path(self.temp_dir.name)
        self.database = self.root / "source.db"
        self.backup = self.root / "backups" / "verified-backup.db"

        connection = sqlite3.connect(self.database)
        try:
            connection.execute("CREATE TABLE sample_records (id INTEGER PRIMARY KEY, label TEXT NOT NULL)")
            connection.execute("INSERT INTO sample_records(label) VALUES (?)", ("test-only-record",))
            connection.commit()
        finally:
            connection.close()

    def test_verified_backup_contains_source_data(self):
        with patch.object(main, "DB_PATH", self.database):
            result = main.create_verified_backup(self.backup)

        self.assertEqual(result, self.backup)
        self.assertTrue(self.backup.is_file())
        self.assertEqual(main.verify_database_file(self.backup), "ok")

        connection = sqlite3.connect(self.backup)
        try:
            row = connection.execute("SELECT label FROM sample_records WHERE id=1").fetchone()
            self.assertEqual(row[0], "test-only-record")
        finally:
            connection.close()

    def test_corrupt_database_is_rejected(self):
        corrupt_file = self.root / "corrupt.db"
        corrupt_file.write_bytes(b"not a SQLite database")
        with self.assertRaises(sqlite3.DatabaseError):
            main.verify_database_file(corrupt_file)


class CoreWorkflowDatabaseTests(unittest.TestCase):
    def setUp(self):
        # Do not depend on ReleaseSanityTests.setUpClass having run first:
        # unittest orders test classes alphabetically, so this class may run earlier.
        source = SOURCE.read_text(encoding="utf-8")
        tree = ast.parse(source)
        schema_node = next(
            node.value for node in tree.body
            if isinstance(node, ast.Assign)
            and any(isinstance(target, ast.Name) and target.id == "SCHEMA"
                    for target in node.targets)
        )
        self.connection = sqlite3.connect(":memory:")
        self.connection.execute("PRAGMA foreign_keys=ON")
        self.connection.executescript(ast.literal_eval(schema_node))
        self.addCleanup(self.connection.close)

    def add_sample_student(self):
        cursor = self.connection.execute(
            """INSERT INTO students
               (student_code, name, monthly_fee, created_at)
               VALUES (?, ?, ?, ?)""",
            ("TEST-001", "Sample Student", 1200, "2026-01-01T09:00:00")
        )
        return cursor.lastrowid

    def test_student_record_can_be_created_updated_and_found(self):
        student_id = self.add_sample_student()
        self.connection.execute(
            "UPDATE students SET phone=?, monthly_fee=? WHERE id=?",
            ("01700000000", 1500, student_id)
        )
        row = self.connection.execute(
            "SELECT name, phone, monthly_fee FROM students WHERE id=?",
            (student_id,)
        ).fetchone()
        self.assertEqual(row, ("Sample Student", "01700000000", 1500))

    def test_duplicate_student_code_is_rejected(self):
        self.add_sample_student()
        with self.assertRaises(sqlite3.IntegrityError):
            self.connection.execute(
                """INSERT INTO students(student_code, name, created_at)
                   VALUES (?, ?, ?)""",
                ("TEST-001", "Duplicate", "2026-01-02T09:00:00")
            )

    def test_attendance_is_saved_and_duplicate_day_is_rejected(self):
        student_id = self.add_sample_student()
        values = (student_id, "2026-01-05", "উপস্থিত", "test", "2026-01-05T09:00:00")
        self.connection.execute(
            """INSERT INTO attendance
               (student_id, attendance_date, status, note, created_at)
               VALUES (?, ?, ?, ?, ?)""",
            values
        )
        with self.assertRaises(sqlite3.IntegrityError):
            self.connection.execute(
                """INSERT INTO attendance
                   (student_id, attendance_date, status, note, created_at)
                   VALUES (?, ?, ?, ?, ?)""",
                values
            )
        count = self.connection.execute(
            "SELECT COUNT(*) FROM attendance WHERE student_id=? AND attendance_date=?",
            (student_id, "2026-01-05")
        ).fetchone()[0]
        self.assertEqual(count, 1)

    def test_payment_and_monthly_fee_allocation_are_linked(self):
        student_id = self.add_sample_student()
        payment = self.connection.execute(
            """INSERT INTO payments
               (receipt_no, student_id, fee_type, fee_month, amount, payment_date, method)
               VALUES (?, ?, ?, ?, ?, ?, ?)""",
            ("TEST-RECEIPT-001", student_id, "মাসিক বেতন", "2026-01",
             1200, "2026-01-05", "নগদ")
        )
        payment_id = payment.lastrowid
        self.connection.execute(
            """INSERT INTO payment_allocations(payment_id, fee_month, amount)
               VALUES (?, ?, ?)""",
            (payment_id, "2026-01", 1200)
        )
        row = self.connection.execute(
            """SELECT p.receipt_no, p.amount, a.fee_month, a.amount
               FROM payments p JOIN payment_allocations a ON a.payment_id=p.id
               WHERE p.id=?""",
            (payment_id,)
        ).fetchone()
        self.assertEqual(row, ("TEST-RECEIPT-001", 1200.0, "2026-01", 1200.0))

    def test_one_payment_can_store_multiple_fee_items(self):
        student_id = self.add_sample_student()
        payment = self.connection.execute(
            """INSERT INTO payments
               (receipt_no, student_id, fee_type, amount, payment_date)
               VALUES (?, ?, ?, ?, ?)""",
            ("TEST-MULTI-001", student_id, "একাধিক ফি", 1800, "2026-01-05")
        )
        payment_id = payment.lastrowid
        self.connection.executemany(
            """INSERT INTO payment_items(payment_id, fee_type, fee_month, amount)
               VALUES (?, ?, ?, ?)""",
            [
                (payment_id, "মাসিক বেতন", "2026-01", 1200),
                (payment_id, "পরীক্ষার ফি", "", 600),
            ]
        )
        rows = self.connection.execute(
            "SELECT fee_type, fee_month, amount FROM payment_items WHERE payment_id=? ORDER BY id",
            (payment_id,)
        ).fetchall()
        self.assertEqual(rows, [
            ("মাসিক বেতন", "2026-01", 1200.0),
            ("পরীক্ষার ফি", "", 600.0),
        ])

    def test_dashboard_monthly_dues_include_itemized_allocations_and_legacy_payments(self):
        student_id = self.add_sample_student()

        # New itemized payment: monthly fee is represented by payment_allocations.
        payment = self.connection.execute(
            """INSERT INTO payments
               (receipt_no, student_id, fee_type, fee_month, amount, payment_date)
               VALUES (?, ?, ?, ?, ?, ?)""",
            ("TEST-ALLOCATED-001", student_id, "একাধিক ফি", "", 1500, "2026-01-05")
        )
        self.connection.execute(
            """INSERT INTO payment_items(payment_id, fee_type, fee_month, amount)
               VALUES (?, ?, ?, ?)""",
            (payment.lastrowid, "মাসিক বেতন", "2026-01", 900)
        )
        self.connection.execute(
            """INSERT INTO payment_allocations(payment_id, fee_month, amount)
               VALUES (?, ?, ?)""",
            (payment.lastrowid, "2026-01", 900)
        )

        # Legacy monthly payment without allocations must still be counted.
        self.connection.execute(
            """INSERT INTO payments
               (receipt_no, student_id, fee_type, fee_month, amount, payment_date)
               VALUES (?, ?, ?, ?, ?, ?)""",
            ("TEST-LEGACY-001", student_id, "মাসিক বেতন", "2026-01", 100, "2026-01-06")
        )

        query = (
            "select s.id,s.monthly_fee,"
            "coalesce((select sum(a.amount) from payment_allocations a "
            "join payments p on p.id=a.payment_id where p.student_id=s.id "
            "and p.deleted_at is null and a.fee_month=?),0) + "
            "coalesce((select sum(p.amount) from payments p where p.student_id=s.id "
            "and p.deleted_at is null and p.fee_type='মাসিক বেতন' "
            "and (p.fee_month=? or (p.fee_month='' and substr(p.payment_date,1,7)=?)) "
            "and not exists (select 1 from payment_allocations a "
            "where a.payment_id=p.id)),0) paid "
            "from students s where s.active=1 and s.deleted_at is null and s.monthly_fee>0"
        )
        row = self.connection.execute(query, ("2026-01",) * 3).fetchone()
        self.assertEqual(row, (student_id, 1200.0, 1000.0))
        self.assertEqual(max(0, row[1] - row[2]), 200.0)

    def test_payment_for_unknown_student_is_rejected(self):
        with self.assertRaises(sqlite3.IntegrityError):
            self.connection.execute(
                """INSERT INTO payments
                   (receipt_no, student_id, fee_type, amount, payment_date)
                   VALUES (?, ?, ?, ?, ?)""",
                ("ORPHAN-RECEIPT", 99999, "অন্যান্য", 500, "2026-01-05")
            )


if __name__ == "__main__":
    unittest.main()
