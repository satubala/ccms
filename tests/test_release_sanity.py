import ast
import pathlib
import re
import sqlite3
import unittest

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


if __name__ == "__main__":
    unittest.main()
