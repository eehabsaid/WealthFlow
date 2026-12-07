"""Big tasks (scripts/traj_tasks_big.json): hand-written, several files each. Only their main file has to exist and be unprotected; an earlier task using that file is no reason to drop them."""

import json
from pathlib import Path

from ai.services.coding.training import traj_tasks
from ai.tests.coding.traj_helper import TaskRepo

BIG = {"id": "B001", "kind": "qa", "template": "big_flow", "goal": "Trace app/calc.py through app/views.py." + traj_tasks.QA_SUFFIX, "file": "app/calc.py", "symbol": "", "line": 1, "why": "x"}


class BigTaskTests(TaskRepo):
    def test_a_big_task_fits_while_its_main_file_exists_even_if_an_earlier_task_used_it(self):
        self.qa_task("I looked at app/calc.py", "")
        self.assertEqual(traj_tasks.task_problems(self.project, [BIG]), {})

    def test_a_big_task_whose_main_file_is_gone_or_protected_is_caught(self):
        gone = traj_tasks.task_problems(self.project, [{**BIG, "file": "app/nothing.py"}])
        self.assertIn("main file", gone["B001"])
        self.assertIn("main file", traj_tasks.task_problems(self.project, [{**BIG, "file": "app/money.py"}])["B001"])

    def test_the_shipped_list_is_well_formed(self):
        tasks = json.loads((Path(__file__).resolve().parents[5] / "scripts" / "traj_tasks_big.json").read_text(encoding="utf-8"))
        self.assertEqual(len(tasks), len({t["id"] for t in tasks}))
        for t in tasks:
            self.assertTrue(t["template"].startswith("big_") and t["kind"] in ("qa", "patch") and t["file"] in t["goal"], t["id"])
            self.assertEqual(t["kind"] == "qa", t["goal"].endswith(traj_tasks.QA_SUFFIX), t["id"])

    def test_with_big_adds_the_big_tasks_once_and_skips_one_whose_file_is_gone(self):
        from ai.services.coding.training import traj_batch
        path = self.root / "big.json"
        path.write_text(json.dumps([BIG, {**BIG, "id": "B002", "goal": "Trace app/nothing.py." + traj_tasks.QA_SUFFIX, "file": "app/nothing.py"}]), encoding="utf-8")
        logged = []
        merged = traj_batch.with_big(self.project, [{"id": "T001"}], path, logged.append)
        self.assertEqual([t["id"] for t in merged], ["T001", "B001"])
        self.assertTrue(any("B002" in line for line in logged))
        self.assertEqual([t["id"] for t in traj_batch.with_big(self.project, merged, path, logged.append)], ["T001", "B001"], "already in the list: not added twice")
