"""Training a version again keeps the earlier run, and approving checked task examples."""

from __future__ import annotations

import os
import tempfile
from unittest.mock import patch

from django.test import SimpleTestCase

from ai.training.services import versions
from ai.training.services.versions import store, train
from ai.training.tests.test_versions import example, make_run


class AgainTest(SimpleTestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.work = folder.name
        self.settings = {**versions.load_settings(), "work_dir": self.work, "min_traces": 1}
        self.base = self.settings["name_prefix"]
        make_run(self.work, "run-wealthflow", self.base)
        make_run(self.work, "run-wealthflow-v2", self.base, [example("old")])
        make_run(self.work, "run-wealthflow-v3", f"{self.base}-v3", [example("old")])
        self.folder = versions.version_dir(self.settings)
        versions.save_store(self.folder, {"a": {"key": "a", "source": "task", "decision": "pending", "task_kind": "patch", "example": example("fix")},
                                          "b": {"key": "b", "source": "task", "decision": "pending", "task_kind": "qa", "example": example("why")}})

    def test_only_checked_changes_are_approved(self):
        self.assertEqual(versions.approve_checked(self.folder, log=lambda _: None), 1)
        rows = versions.load_store(self.folder)
        self.assertEqual((rows["a"]["decision"], rows["b"]["decision"]), ("approved", "pending"))

    def test_the_same_version_is_trained_again_and_the_earlier_run_is_kept(self):
        versions.approve_checked(self.folder, log=lambda _: None)
        seen = {}

        def prepared(cfg, dataset, new, model, **_):
            seen.update(name=cfg.new_model, source=model, new=new, adapter=cfg.initial_adapter_dir)
            return {"status": "not_ready"}

        with patch.object(train.pipeline, "current_model", return_value=self.base), patch.object(train.train_stage, "run_prepared", prepared), \
                patch.object(train.train_stage, "explain", return_value=""):
            versions.train_again(self.settings, 3, log=lambda _: None)
        self.assertEqual((seen["name"], seen["source"], seen["new"]), (f"{self.base}-v3", self.base, 1))
        self.assertIn("run-wealthflow-v2", seen["adapter"])
        self.assertTrue(os.path.isfile(os.path.join(self.work, "run-wealthflow-v3-previous", "out", "result.json")))

    def test_the_model_in_use_is_never_replaced(self):
        with patch.object(train.pipeline, "current_model", return_value=f"{self.base}-v3"), self.assertRaises(ValueError):
            versions.train_again(self.settings, 3, log=lambda _: None)
        self.assertTrue(os.path.isdir(os.path.join(self.work, "run-wealthflow-v3")))


class TaskCollectTest(SimpleTestCase):
    def test_a_native_task_example_is_stored_with_its_tool_definitions(self):
        found = {"stats": {"tasks": 2, "dropped:too_long": 1}, "candidates": [
            {"key": "t#0", "task_kind": "patch", "tools": ["read_file"], "tool_specs": [{"type": "function"}], **example("native")}]}
        said = []
        with patch.object(store.ledger_traj, "extract", return_value=found), patch.object(store.ledger_traj, "reviewed_decisions", return_value={}):
            [(source, decision, line, kind)] = list(store._task_candidates(said.append))
        self.assertEqual((source, decision, kind, line["tools"]), ("task", "pending", "patch", [{"type": "function"}]))
        self.assertIn("too_long x1", said[0])
