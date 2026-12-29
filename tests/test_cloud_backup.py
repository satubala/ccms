import sqlite3
import tempfile
import unittest
from unittest import mock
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
    def test_archive_restores_database_student_photos_and_receipts(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            source_db = root / "source.db"
            source_photos = root / "source_photos"
            source_photos.mkdir()
            (source_photos / "student_1.jpg").write_bytes(b"synthetic-photo")
            source_receipts = root / "source_receipts"
            source_receipts.mkdir()
            (source_receipts / "receipt_1.pdf").write_bytes(b"synthetic-pdf")
            connection = sqlite3.connect(source_db)
            connection.execute("CREATE TABLE students(id INTEGER PRIMARY KEY, name TEXT)")
            connection.execute("INSERT INTO students(name) VALUES('Synthetic Student')")
            connection.commit()
            connection.close()

            archive = root / "backup.zip"
            cloud_backup._make_archive(source_db, source_photos, archive, source_receipts)

            target_db = root / "target.db"
            connection = sqlite3.connect(target_db)
            connection.execute("CREATE TABLE students(id INTEGER PRIMARY KEY, name TEXT)")
            connection.execute("INSERT INTO students(name) VALUES('Old Local Record')")
            connection.commit()
            connection.close()
            target_photos = root / "target_photos"
            target_photos.mkdir()
            (target_photos / "old.jpg").write_bytes(b"old-photo")
            target_receipts = root / "target_receipts"
            target_receipts.mkdir()
            (target_receipts / "old.pdf").write_bytes(b"old-pdf")

            cloud_backup.restore_backup_archive(
                archive, target_db, target_photos, verify_database_file, target_receipts
            )

            connection = sqlite3.connect(target_db)
            names = [row[0] for row in connection.execute("SELECT name FROM students")]
            connection.close()
            self.assertEqual(names, ["Synthetic Student"])
            self.assertEqual((target_photos / "student_1.jpg").read_bytes(), b"synthetic-photo")
            self.assertFalse((target_photos / "old.jpg").exists())
            self.assertEqual((target_receipts / "receipt_1.pdf").read_bytes(), b"synthetic-pdf")
            self.assertFalse((target_receipts / "old.pdf").exists())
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


    def test_upload_closes_archive_stream_before_temp_directory_cleanup(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            db_path = root / "database.db"
            db_path.write_bytes(b"placeholder")
            photo_dir = root / "photos"
            photo_dir.mkdir()
            service = mock.Mock()
            service.files.return_value.create.return_value.execute.return_value = {
                "id": "drive-file-id",
                "name": cloud_backup.BACKUP_FILE_NAME,
            }
            captured = {}

            class FakeMediaUpload:
                def __init__(self, stream, **kwargs):
                    captured["stream"] = stream

            def make_archive(db, photos, archive_path, receipts=None):
                captured["archive_path"] = archive_path
                archive_path.write_bytes(b"synthetic-zip-content")

            with (
                mock.patch.object(cloud_backup, "_service", return_value=service),
                mock.patch.object(cloud_backup, "_folder_id", return_value="folder-id"),
                mock.patch.object(cloud_backup, "_backup_file_id", return_value=None),
                mock.patch.object(cloud_backup, "_make_archive", side_effect=make_archive),
                mock.patch.object(cloud_backup, "MediaIoBaseUpload", FakeMediaUpload),
            ):
                result = cloud_backup.upload_latest_backup(db_path, photo_dir)

            self.assertEqual(result["id"], "drive-file-id")
            self.assertTrue(captured["stream"].closed)
            self.assertFalse(captured["archive_path"].exists())


if __name__ == "__main__":
    unittest.main()
