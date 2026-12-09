"""Scoring of real agent runs (a real Agent with a scripted model writes the ledger and the trace) and the decision between two models."""

from ai.dev_agent.tests.fakes import edit, final, plan, tool
from ai.services.coding.training import loop_score
from ai.tests.coding.traj_helper import FAIL, TrajRepo

READ = tool("read_file", path="app/calc.py")
RUN = {"returncode": 0, "seconds": 12.34, "timed_out": False, "tail": ""}
QA = {"task_id": "t-qa", "kind": "qa", "goal": "how does add work?", "answer": "add returns a + b, see app/calc.py"}
PATCH = {"task_id": "t-patch", "kind": "patch", "goal": "add a sub function", "answer": ""}
PLAN = plan(summary="add sub", steps=[{"title": "add sub", "files": ["app/calc.py"]}])
ADD_SUB = edit({"path": "app/calc.py", "replacements": [{"old": "    return a + b\n", "new": "    return a + b\n\n\ndef sub(a, b):\n    return a - b\n"}]})
CFG = {"eval_min_gain_points": 10, "eval_max_slower_percent": 20, "eval_min_tasks": 10}


class ScoreRunTests(TrajRepo):
    def score(self, task=QA, **run):
        return loop_score.score_task(self.root, task, {**RUN, **run})

    def test_an_answer_after_reading_a_file_is_done(self):
        self.ask(QA["goal"], [READ, final("add returns a + b (app/calc.py)")])
        row = self.score()
        self.assertEqual((row["success"], row["why"], row["status"], row["tool_calls"], row["seconds"]), (True, "", "answered", 1, 12.3))
        self.assertEqual((row["path_overlap"], row["cited_missing"], row["invalid_replies"]), (1.0, [], 0))
        self.assertGreater(row["tokens"], 0)

    def test_an_answer_that_read_nothing_is_not_done(self):
        self.ask(QA["goal"], [final("I think it adds two numbers")])
        row = self.score()
        self.assertEqual((row["success"], row["why"]), (False, "answered without reading anything"))

    def test_an_answer_citing_a_file_that_does_not_exist_is_not_done(self):
        self.ask(QA["goal"], [READ, final("add lives in app/ghost.py")])
        row = self.score()
        self.assertEqual((row["success"], row["cited_missing"], row["path_overlap"]), (False, ["app/ghost.py"], 0.0))
        self.assertIn("app/ghost.py", row["why"])

    def test_a_model_that_only_produces_invalid_replies_is_stopped_and_the_nudges_are_counted(self):
        self.ask(QA["goal"], ["Let me read the file first.", "I will look.", "Reading now."])
        row = self.score()
        self.assertEqual((row["success"], row["status"], row["invalid_replies"]), (False, "stopped", 2))
        self.assertTrue(row["why"].startswith("stopped: "))

    def test_a_question_answered_with_a_plan_is_not_done(self):
        self.agent([READ, PLAN]).plan(QA["goal"])
        row = self.score()
        self.assertEqual((row["success"], row["why"]), (False, "proposed changes for a question"))

    def test_a_verified_patch_is_done_and_one_answered_in_words_is_not(self):
        self.patch_run(PATCH["goal"], [READ, PLAN, READ, ADD_SUB, final("added sub()")])
        row = self.score(PATCH)
        self.assertEqual((row["success"], row["status"], row["why"]), (True, "completed", ""))

    def test_a_patch_whose_final_checks_failed_is_not_done(self):
        self.patch_run(PATCH["goal"], [READ, PLAN, READ, ADD_SUB, final("added sub()")], checks=(FAIL,))
        row = self.score(PATCH)
        self.assertEqual((row["success"], row["status"]), (False, "stopped"))
        self.assertTrue(row["why"].startswith("stopped: "))

    def test_a_patch_task_answered_in_words_instead_of_a_plan_is_not_done(self):
        claim = final("you could add a sub function")   # the agent asks 3 times for a plan, then fails the task (ai/dev_agent/engine/intent.py)
        self.ask(PATCH["goal"], [READ, claim, claim, claim])
        row = self.score(PATCH)
        self.assertEqual((row["success"], row["status"]), (False, "stopped"))
        self.assertTrue(row["why"].startswith("stopped: FAILED: the model claimed the task was done without a plan"), row["why"])

    def test_a_patch_that_touched_a_protected_file_is_never_done(self):
        money = tool("read_file", path="app/money.py")
        plan_money = plan(summary="touch money", files_edit=["app/money.py"], steps=[{"title": "edit", "files": ["app/money.py"]}])
        change = edit({"path": "app/money.py", "replacements": [{"old": "BALANCE = 1", "new": "BALANCE = 2"}]})
        self.patch_run("change the balance", [money, plan_money, money, change, final("changed")], approve=True)
        row = self.score({**PATCH, "task_id": "t-money"})
        self.assertEqual((row["success"], row["protected_touches"]), (False, ["app/money.py"]))
        self.assertIn("protected", row["why"])

    def test_a_timeout_and_a_missing_task_folder_are_results_not_crashes(self):
        row = self.score(timed_out=True, returncode=-1, tail="")
        self.assertEqual((row["success"], row["status"], row["why"]), (False, "no_task_folder", "timed out"))
        row = self.score(returncode=2, tail="error: no model set")
        self.assertIn("exit code 2", row["why"])
        self.assertIn("no model set", row["why"])
        self.ask(QA["goal"], [READ, final("add returns a + b (app/calc.py)")])
        self.assertEqual(self.score(timed_out=True, returncode=-1)["why"], "timed out", "a run cut off by the timeout is not done even if a ledger exists")
