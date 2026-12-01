"""Tests for WealthFlowTestRunner parallel SQLite worker setup."""

from types import SimpleNamespace
from unittest.mock import MagicMock, patch

from django.conf import settings
from django.test import SimpleTestCase

from wealthflow.test_runner import (
    WealthFlowParallelTestSuite,
    WealthFlowTestRunner,
    _patch_sqlite_worker_connection,
    _setup_sqlite_worker_connection,
)


class ParallelTestRunnerTests(SimpleTestCase):
    """Verify parallel runner configuration and worker DB routing."""

    def test_settings_wire_custom_test_runner(self):
        self.assertEqual(
            settings.TEST_RUNNER,
            "wealthflow.test_runner.WealthFlowTestRunner",
        )
        self.assertIs(
            WealthFlowTestRunner.parallel_test_suite,
            WealthFlowParallelTestSuite,
        )
        self.assertIs(
            WealthFlowParallelTestSuite.process_setup,
            _patch_sqlite_worker_connection,
        )

    def test_worker_connection_uses_cloned_file_db(self):
        cloned = {"NAME": "C:/temp/wealthflow_test_123_2.sqlite3"}
        conn = SimpleNamespace(
            settings_dict={
                "NAME": "C:/temp/wealthflow_test_123.sqlite3",
                "TEST": {"NAME": "C:/temp/wealthflow_test_123.sqlite3"},
            },
            close=MagicMock(),
        )
        creation = SimpleNamespace(
            connection=conn,
            is_in_memory_db=lambda name: name == ":memory:" or "mode=memory" in name,
            get_test_db_clone_settings=MagicMock(return_value=cloned),
        )

        _setup_sqlite_worker_connection(creation, 2)

        creation.get_test_db_clone_settings.assert_called_once_with(2)
        self.assertEqual(conn.settings_dict["NAME"], cloned["NAME"])
        conn.close.assert_called_once()

    def test_worker_connection_delegates_in_memory_db(self):
        conn = SimpleNamespace(
            settings_dict={"NAME": ":memory:", "TEST": {"NAME": ":memory:"}},
        )
        creation = SimpleNamespace(
            connection=conn,
            is_in_memory_db=lambda name: name == ":memory:" or "mode=memory" in name,
        )

        with patch("wealthflow.test_runner._ORIGINAL_SETUP_WORKER") as orig:
            _setup_sqlite_worker_connection(creation, 1)
            orig.assert_called_once_with(creation, 1)
