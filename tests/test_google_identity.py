import json
import os
import tempfile
import unittest
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import patch

import google_identity


class GoogleIdentityTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.client_path = Path(self.temp.name) / "google_oauth_client.json"
        self.client_path.write_text(json.dumps({
            "installed": {"client_id": "ccms-test-client.apps.googleusercontent.com"}
        }), encoding="utf-8")

    @patch("google_identity.id_token.verify_oauth2_token")
    @patch("google_identity.InstalledAppFlow.from_client_secrets_file")
    def test_verified_google_identity_uses_pkce_and_nonce(self, make_flow, verify_token):
        flow = SimpleNamespace(credentials=SimpleNamespace(id_token="signed-id-token"))
        make_flow.return_value = flow

        def run_local_server(**kwargs):
            flow.nonce = kwargs["nonce"]
        flow.run_local_server = run_local_server
        verify_token.side_effect = lambda token, request, audience: {
            "sub": "google-subject-123",
            "email": "admin@example.com",
            "email_verified": True,
            "iss": "https://accounts.google.com",
            "nonce": flow.nonce,
        }

        with patch.object(google_identity, "_client_file", return_value=self.client_path):
            identity = google_identity.authenticate_google_account()

        self.assertEqual(identity, {
            "sub": "google-subject-123",
            "email": "admin@example.com",
        })
        args, kwargs = make_flow.call_args
        self.assertEqual(kwargs["scopes"], [
            "openid",
            "https://www.googleapis.com/auth/userinfo.email",
            "https://www.googleapis.com/auth/userinfo.profile",
        ])
        self.assertTrue(kwargs["code_verifier"])
        self.assertEqual(verify_token.call_args.kwargs["audience"],
                         "ccms-test-client.apps.googleusercontent.com")

    @patch("google_identity.id_token.verify_oauth2_token")
    @patch("google_identity.InstalledAppFlow.from_client_secrets_file")
    def test_rejects_nonce_mismatch(self, make_flow, verify_token):
        flow = SimpleNamespace(credentials=SimpleNamespace(id_token="signed-id-token"))
        flow.run_local_server = lambda **kwargs: None
        make_flow.return_value = flow
        verify_token.return_value = {
            "sub": "google-subject-123",
            "email": "admin@example.com",
            "email_verified": True,
            "iss": "https://accounts.google.com",
            "nonce": "wrong-nonce",
        }
        with patch.object(google_identity, "_client_file", return_value=self.client_path):
            with self.assertRaises(PermissionError):
                google_identity.authenticate_google_account()


if __name__ == "__main__":
    unittest.main()
