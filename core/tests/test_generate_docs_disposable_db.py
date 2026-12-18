"""generate_docs must run on a disposable DB copy, never the tracked db.sqlite3."""

import os
import sys
import tempfile
import unittest
from unittest import mock

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "..", "scripts"))

import generate_docs  # noqa: E402


class GenerateDocsDisposableDbTests(unittest.TestCase):
    def test_setup_points_server_at_disposable_copy_not_tracked_db(self):
        with tempfile.TemporaryDirectory() as tmp:
            tracked = os.path.join(tmp, "db.sqlite3")
            open(tracked, "w").close()
            with mock.patch.object(generate_docs, "BASE_DIR", tmp):
                name = generate_docs.disposable_db_setup()
            self.assertNotEqual(name, "db.sqlite3")
            self.assertEqual(os.environ.get("WEALTHFLOW_DB_NAME"), name)
            self.assertTrue(os.path.exists(os.path.join(tmp, name)))
            # cleanup removes the disposable file and its WAL/SHM sidecars
            with mock.patch.object(generate_docs, "BASE_DIR", tmp):
                generate_docs.disposable_db_cleanup()
            self.assertFalse(os.path.exists(os.path.join(tmp, name)))

    def test_mask_identity_writes_demo_email_for_captured_user(self):
        fake_qs = mock.Mock()
        fake_qs.update.return_value = 1
        fake_model = mock.Mock()
        fake_model.objects.filter.return_value = fake_qs
        with mock.patch.dict(os.environ, {"WEALTHFLOW_DB_NAME": "db_docs_run.sqlite3"}), mock.patch.object(generate_docs, "assert_connected_to_disposable"):
            with mock.patch("django.setup", autospec=True) as setup:
                with mock.patch("django.contrib.auth.get_user_model", return_value=fake_model), mock.patch("django.apps.apps.get_model") as get_model:
                    generate_docs.mask_identity_on_disposable_db("eehab_said")
        get_model.return_value.objects.filter.return_value.update.assert_called_once_with(full_name="Demo User")
        setup.assert_called_once()
        fake_model.objects.filter.assert_called_once_with(username="eehab_said")
        fake_qs.update.assert_called_once_with(email="user@example.com", first_name="Demo", last_name="User")

    def test_mask_identity_is_noop_without_username(self):
        with mock.patch("django.setup", autospec=True) as setup:
            generate_docs.mask_identity_on_disposable_db(None)
        setup.assert_not_called()
