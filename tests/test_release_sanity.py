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

    def test_version_is_500(self):
        match = re.search(r"^APP_VERSION\s*=\s*['\"]([^'\"]+)", self.source, re.M)
        self.assertIsNotNone(match)
        self.assertEqual(match.group(1), "5.0.0")

    def test_source_parses(self):
        compile(self.tree, str(SOURCE), "exec")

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
                             "payment_allocations", "settings",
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


if __name__ == "__main__":
    unittest.main()
