"""Tests never touch the development database (db.sqlite3): the guard, the identity-masking scenario, real-file integrity."""

import json
import os
import sqlite3
import sys
import tempfile
from pathlib import Path
from unittest import mock

from django.conf import settings
from django.contrib.auth import get_user_model
from django.test import Client, SimpleTestCase, TestCase

from core.models import Currency, UserProfile
from wealthflow import db_guard
from wealthflow.db_guard import DevDatabaseWatch, UnsafeDatabaseError
from wealthflow.test_runner import WealthFlowTestRunner

sys.path.insert(0, str(Path(settings.BASE_DIR) / "scripts"))
import generate_docs  # noqa: E402


def _make_db(path, first="Real", last="Person", email="real@example.com"):
    con = sqlite3.connect(path)
    con.execute("create table auth_user (id integer, username text, first_name text, last_name text, email text)")
    con.execute("insert into auth_user values (1, 'owner', ?, ?, ?)", (first, last, email))
    con.commit()
    con.close()


def _row(path):
    con = sqlite3.connect(path)
    try:
        return con.execute("select first_name, last_name, email from auth_user").fetchone()
    finally:
        con.close()


class GuardRulesTests(SimpleTestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.base = self.tmp.name

    def test_every_spelling_of_the_development_database_is_recognised(self):
        _make_db(os.path.join(self.base, "db.sqlite3"))
        os.symlink(os.path.join(self.base, "db.sqlite3"), os.path.join(self.base, "alias.sqlite3"))
        for name in ("db.sqlite3", "./db.sqlite3", "sub/../db.sqlite3", os.path.join(self.base, "db.sqlite3"), "alias.sqlite3"):
            self.assertTrue(db_guard.is_dev_database(name, self.base), name)
            with self.assertRaises(UnsafeDatabaseError):
                db_guard.assert_not_dev_database(name, "A test", self.base)

    def test_disposable_names_and_memory_databases_pass(self):
        for name in ("db_e2e_test_1.sqlite3", "db_docs_run.sqlite3", ":memory:", "file:memdb1?mode=memory", "/tmp/wealthflow_test_1.sqlite3"):
            self.assertFalse(db_guard.is_dev_database(name, self.base), name)

    def test_scripts_need_a_disposable_env_name(self):
        for value in (None, "", "db.sqlite3", "./db.sqlite3", os.path.join(self.base, "db.sqlite3")):
            env = {k: v for k, v in os.environ.items() if k != "WEALTHFLOW_DB_NAME"}
            if value is not None:
                env["WEALTHFLOW_DB_NAME"] = value
            with mock.patch.dict(os.environ, env, clear=True), self.assertRaises(UnsafeDatabaseError):
                db_guard.disposable_database_path("A script", self.base)
        with mock.patch.dict(os.environ, {"WEALTHFLOW_DB_NAME": "db_e2e_1.sqlite3"}):
            self.assertEqual(db_guard.disposable_database_path("A script", self.base), os.path.join(self.base, "db_e2e_1.sqlite3"))

    def test_the_connection_itself_is_checked_not_the_env_var(self):
        dev = os.path.join(self.base, "db.sqlite3")
        with mock.patch.dict(os.environ, {"WEALTHFLOW_DB_NAME": "db_e2e_1.sqlite3"}), mock.patch.object(db_guard, "connected_database_path", return_value=dev):
            with self.assertRaises(UnsafeDatabaseError):
                db_guard.guard_script("A script", self.base)
        other = os.path.join(self.base, "other.sqlite3")
        with mock.patch.object(db_guard, "connected_database_path", return_value=other), self.assertRaises(UnsafeDatabaseError):
            db_guard.assert_connected_to_disposable("A script", expected="db_docs_run.sqlite3", base_dir=self.base)

    def test_the_watch_reports_a_change_but_never_restores_or_deletes(self):
        dev = os.path.join(self.base, "db.sqlite3")
        _make_db(dev)
        watch = DevDatabaseWatch(self.base)
        watch.check("A run")
        con = sqlite3.connect(dev)
        con.execute("update auth_user set first_name='Changed'")
        con.commit()
        con.close()
        with self.assertRaises(UnsafeDatabaseError):
            watch.check("A run")
        self.assertEqual(_row(dev)[0], "Changed")

    def test_the_test_runner_refuses_a_test_database_named_db_sqlite3(self):
        fake = mock.Mock(DATABASES={"default": {**settings.DATABASES["default"], "TEST": {"NAME": "db.sqlite3"}}})
        with mock.patch("wealthflow.test_runner.settings", fake), self.assertRaises(UnsafeDatabaseError):
            WealthFlowTestRunner().setup_databases()


class IdentityMaskingRegressionTests(SimpleTestCase):
    """The exact scenario: Django was initialised on db.sqlite3 before WEALTHFLOW_DB_NAME was switched."""

    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.dev = os.path.join(self.tmp.name, "db.sqlite3")
        _make_db(self.dev)
        patcher = mock.patch.object(generate_docs, "BASE_DIR", self.tmp.name)
        patcher.start()
        self.addCleanup(patcher.stop)

    def _mask(self, connected):
        with mock.patch.dict(os.environ, {"WEALTHFLOW_DB_NAME": generate_docs.DISPOSABLE_DB}), mock.patch("django.setup"):
            with mock.patch.object(db_guard, "connected_database_path", return_value=connected):
                with mock.patch("django.contrib.auth.get_user_model") as get_user_model, mock.patch("django.apps.apps.get_model"):
                    try:
                        generate_docs.mask_identity_on_disposable_db("owner")
                    finally:
                        self.touched = get_user_model.called

    def test_masking_refuses_and_changes_nothing_when_connected_to_the_development_database(self):
        before = db_guard.fingerprint(self.tmp.name)
        with self.assertRaises(UnsafeDatabaseError):
            self._mask(self.dev)
        self.assertFalse(self.touched)
        self.assertEqual(_row(self.dev), ("Real", "Person", "real@example.com"))
        self.assertEqual(db_guard.fingerprint(self.tmp.name), before)

    def test_masking_refuses_when_connected_to_any_other_database(self):
        with self.assertRaises(UnsafeDatabaseError):
            self._mask(os.path.join(self.tmp.name, "db_e2e_other.sqlite3"))
        self.assertFalse(self.touched)

    def test_masking_runs_on_the_disposable_copy(self):
        self._mask(os.path.join(self.tmp.name, generate_docs.DISPOSABLE_DB))
        self.assertTrue(self.touched)
        self.assertEqual(_row(self.dev), ("Real", "Person", "real@example.com"))


class RealDatabaseIntegrityTests(TestCase):
    """Profiles, theme preferences and financial rows written by tests stay in the test database."""

    @classmethod
    def setUpClass(cls):
        cls.watch = DevDatabaseWatch()
        super().setUpClass()

    @classmethod
    def tearDownClass(cls):
        super().tearDownClass()
        cls.watch.check("The integrity tests")

    def test_tests_run_on_their_own_database(self):
        self.assertFalse(db_guard.is_dev_database(db_guard.connected_database_path()))

    def test_profile_theme_and_financial_writes_never_reach_the_development_database(self):
        user = get_user_model().objects.create_user("iso_user", "iso@example.com", "pw-12345-Ab", first_name="Iso", last_name="Lated")
        UserProfile.objects.update_or_create(user=user, defaults={"onboarding_completed": True})
        client = Client(HTTP_HOST="localhost")
        client.force_login(user)
        body = json.dumps({"key": "active_theme", "value": "lavender-mist"})
        self.assertEqual(client.post("/api/settings/", body, content_type="application/json").status_code, 200)
        Currency.objects.create(owner=user, code="XTS", name="Test Currency", symbol="X")
        user.refresh_from_db()
        self.assertEqual((user.first_name, user.email), ("Iso", "iso@example.com"))
        self.watch.check("Profile, theme and financial writes")
