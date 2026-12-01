"""Custom Django test runner fixing SQLite file-based DBs under --parallel on Windows."""

from django.db.backends.sqlite3.creation import DatabaseCreation
from django.test.runner import DiscoverRunner, ParallelTestSuite


_ORIGINAL_SETUP_WORKER = DatabaseCreation.setup_worker_connection


def _setup_sqlite_worker_connection(self, _worker_id):
    """Point spawned workers at their cloned file-based SQLite DB when configured."""
    test_name = self.connection.settings_dict.get("TEST", {}).get("NAME") or ":memory:"
    if self.is_in_memory_db(test_name):
        return _ORIGINAL_SETUP_WORKER(self, _worker_id)

    # Django's default spawn handler hardcodes `file:<alias>_<id>.sqlite3` and copies
    # it into memory, which fails when TEST["NAME"] is a file path and breaks live tests.
    settings_dict = self.get_test_db_clone_settings(_worker_id)
    self.connection.settings_dict.update(settings_dict)
    self.connection.close()


def _patch_sqlite_worker_connection():
    """Install the worker connection fix inside each spawned worker process."""
    DatabaseCreation.setup_worker_connection = _setup_sqlite_worker_connection


class WealthFlowParallelTestSuite(ParallelTestSuite):
    """ParallelTestSuite that patches SQLite worker connection setup in child processes."""

    process_setup = _patch_sqlite_worker_connection


class WealthFlowTestRunner(DiscoverRunner):
    """DiscoverRunner using WealthFlowParallelTestSuite for --parallel runs."""

    parallel_test_suite = WealthFlowParallelTestSuite
