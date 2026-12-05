"""Regression: SQLite must take the write lock up front (BEGIN IMMEDIATE).

Deferred transactions that read then write deadlock under concurrent requests
and fail with "database is locked" right away, which returned HTTP 500 from
POST /api/settings/ on the dashboard.
"""

from django.conf import settings
from django.db import connection
from django.test import SimpleTestCase


class SqliteTransactionModeTests(SimpleTestCase):
    def test_default_database_uses_immediate_transactions(self):
        options = settings.DATABASES["default"]["OPTIONS"]
        self.assertEqual(options.get("transaction_mode"), "IMMEDIATE")

    def test_busy_timeout_is_kept(self):
        self.assertEqual(settings.DATABASES["default"]["OPTIONS"].get("timeout"), 20)

    def test_connection_settings_reflect_immediate_mode(self):
        if connection.vendor != "sqlite":
            self.skipTest("SQLite only")
        self.assertEqual(connection.settings_dict["OPTIONS"].get("transaction_mode"), "IMMEDIATE")
