"""Custom Django test runner fixing SQLite file-based DBs under --parallel on Windows."""

import os
import shutil
import tempfile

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

    def setup_test_environment(self, **kwargs):
        """Tests never write the real AI trace file: it points at a temporary file (the env var is inherited by parallel workers)."""
        super().setup_test_environment(**kwargs)
        if not os.environ.get("WEALTHFLOW_TRACE_STORE"):
            self._trace_dir = tempfile.mkdtemp(prefix="wf_trace_run_")
            os.environ["WEALTHFLOW_TRACE_STORE"] = os.path.join(self._trace_dir, "agent_trace_store.jsonl")

    def teardown_test_environment(self, **kwargs):
        if getattr(self, "_trace_dir", None):
            os.environ.pop("WEALTHFLOW_TRACE_STORE", None)
            shutil.rmtree(self._trace_dir, ignore_errors=True)
        super().teardown_test_environment(**kwargs)
