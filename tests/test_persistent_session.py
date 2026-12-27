import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

import persistent_session


class PersistentSessionTests(unittest.TestCase):
    def test_session_round_trip_and_explicit_clear(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            with patch.object(persistent_session, "APP_DIR", root), \
                 patch.object(persistent_session, "SESSION_FILE", root / "session.bin"), \
                 patch.object(persistent_session, "_dpapi", side_effect=lambda data, decrypt: data):
                persistent_session.save_session("google-sub-123", "admin@example.com")
                self.assertEqual(
                    persistent_session.load_session(),
                    {"sub": "google-sub-123", "email": "admin@example.com"},
                )
                persistent_session.clear_session()
                self.assertIsNone(persistent_session.load_session())
                self.assertFalse((root / "session.bin").exists())

    def test_corrupt_session_is_cleared(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            session_file = root / "session.bin"
            session_file.write_bytes(b"corrupt")
            with patch.object(persistent_session, "APP_DIR", root), \
                 patch.object(persistent_session, "SESSION_FILE", session_file), \
                 patch.object(persistent_session, "_dpapi", side_effect=ValueError("bad data")):
                self.assertIsNone(persistent_session.load_session())
                self.assertFalse(session_file.exists())


if __name__ == "__main__":
    unittest.main()
