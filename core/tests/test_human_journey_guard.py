"""The human E2E journey writes records, so it must refuse to run against the real database."""

import os
from unittest import mock

from django.test import SimpleTestCase

from tests.human.store import db_path


class HumanJourneyDatabaseGuardTests(SimpleTestCase):
    def test_refuses_when_no_disposable_copy_is_named(self):
        with mock.patch.dict(os.environ, {}, clear=False):
            os.environ.pop("WEALTHFLOW_DB_NAME", None)
            with self.assertRaises(RuntimeError):
                db_path()

    def test_refuses_the_real_database_name(self):
        with mock.patch.dict(os.environ, {"WEALTHFLOW_DB_NAME": "db.sqlite3"}):
            with self.assertRaises(RuntimeError):
                db_path()

    def test_accepts_a_disposable_copy(self):
        with mock.patch.dict(os.environ, {"WEALTHFLOW_DB_NAME": "db_e2e_run.sqlite3"}):
            self.assertTrue(db_path().endswith("db_e2e_run.sqlite3"))
