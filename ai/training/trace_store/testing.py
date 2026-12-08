"""Test helper: every test that records runs gets its own empty trace file, so no test ever touches the real one."""

from __future__ import annotations

import os
import tempfile

from ai.training.trace_store import file_io


class TraceStoreIsolation:
    """Mixin for TestCase classes: points the trace file at a fresh temporary file for the test and restores the old path afterwards."""

    def setUp(self):
        super().setUp()
        folder = tempfile.mkdtemp(prefix="wf_trace_")
        previous = os.environ.get(file_io.ENV_PATH)
        os.environ[file_io.ENV_PATH] = os.path.join(folder, file_io.FILE_NAME)
        self.addCleanup(self._restore_trace_path, previous)

    @staticmethod
    def _restore_trace_path(previous):
        if previous is None:
            os.environ.pop(file_io.ENV_PATH, None)
        else:
            os.environ[file_io.ENV_PATH] = previous
