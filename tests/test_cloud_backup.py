import sqlite3
import tempfile
import unittest
import zipfile
from pathlib import Path

import cloud_backup


def verify_database_file(path):
    connection = sqlite3.connect(str(path))
    try:
        return connection.execute("PRAGMA quick_check").fetchone()[0]
    finally:
        connection.close()


class CloudBackupArchiveTests(unittest.TestCase):
    def test_archive_restores_database_and_student_photos(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            source_db = root / "source.db"
            source_photos = root / "source_photos"
            source_photos.mkdir()
            (source_photos / "student_1.jpg").write_bytes(b"synthetic-photo")
            connection = sqlite3.connect(source_db)
            connection.execute("CREATE TABLE students(id INTEGER PRIMARY KEY, name TEXT)")
            connection.execute("INSERT INTO students(name) VALUES('Synthetic Student')")
            connection.commit()
            connection.close()

            archive = root / "backup.zip"
            cloud_backup._make_archive(source_db, source_photos, archive)

            target_db = root / "target.db"
            connection = sqlite3.connect(target_db)
            connection.execute("CREATE TABLE students(id INTEGER PRIMARY KEY, name TEXT)")
            connection.execute("INSERT INTO students(name) VALUES('Old Local Record')")
            connection.commit()
            connection.close()
            target_photos = root / "target_photos"
            target_photos.mkdir()
            (target_photos / "old.jpg").write_bytes(b"old-photo")

            cloud_backup.restore_backup_archive(
                archive, target_db, target_photos, verify_database_file
            )

            connection = sqlite3.connect(target_db)
            names = [row[0] for row in connection.execute("SELECT name FROM students")]
            connection.close()
            self.assertEqual(names, ["Synthetic Student"])
            self.assertEqual((target_photos / "student_1.jpg").read_bytes(), b"synthetic-photo")
            self.assertFalse((target_photos / "old.jpg").exists())
            self.assertEqual(verify_database_file(target_db), "ok")

    def test_restore_rejects_path_traversal(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            archive = root / "unsafe.zip"
            database = root / "empty.db"
            connection = sqlite3.connect(database)
            connection.execute("CREATE TABLE sample(value TEXT)")
            connection.commit()
            connection.close()
            with zipfile.ZipFile(archive, "w") as output:
                output.write(database, "database/ccms.db")
                output.writestr("manifest.json", '{"app":"CCMS","format":1}')
                output.writestr("student_photos/../../outside.txt", "unsafe")
            with self.assertRaises(ValueError):
                cloud_backup.restore_backup_archive(
                    archive, root / "target.db", root / "photos", verify_database_file
                )


if __name__ == "__main__":
    unittest.main()
