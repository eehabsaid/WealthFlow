"""Native tool-calling task logs (what the dev agent writes with Ollama) become training examples: real Agent, real tools and logging, scripted model."""

from unittest.mock import patch

from ai.dev_agent.engine import verify
from ai.dev_agent.engine.loop import Agent
from ai.dev_agent.providers.base import Reply
from ai.dev_agent.service import trajectory
from ai.dev_agent.settings.store import Settings
from ai.dev_agent.tests.fakes import Approver
from ai.dev_agent.tests.native_fakes import Native, call, say
from ai.services.coding.training import ledger_traj
from ai.services.coding.training import ledger_traj_check as check
from ai.tests.coding.traj_helper import PASS, PATCH_GOAL, QA_GOAL, TrajRepo

READ = ("read_file", {"path": "app/calc.py"})
EDIT = ("edit_file", {"path": "app/calc.py", "old": "    return a + b\n", "new": "    return a + b\n\n\ndef sub(a, b):\n    return a - b\n"})
PLAN = ("submit_plan", {"summary": "add sub", "steps": [{"title": "add sub", "files": ["app/calc.py"]}], "files_edit": ["app/calc.py"]})


def logged(*pairs, thinking: str = "") -> Reply:
    """A native reply with the provider's raw message, as the Ollama adapter returns it."""
    reply = call(*pairs)
    reply.raw = {"message": {"role": "assistant", "thinking": thinking, "tool_calls": [{"function": {"name": n, "arguments": a}} for n, a in pairs]}}
    return reply


class NativeTrajectoryTest(TrajRepo):
    def _agent(self, replies) -> Agent:
        return Agent(self.project, Native(replies), Settings(self.project).load(), Approver(False), events=True)

    def test_a_question_becomes_a_native_example(self):
        ledger = self._agent([logged(READ, thinking="look first"), say("add returns a + b (app/calc.py).")]).plan(QA_GOAL)
        self.assertEqual(ledger.data["status"], "answered")
        [example] = ledger_traj.extract(self.project)["candidates"]
        roles = [m["role"] for m in example["messages"]]
        self.assertEqual(roles, ["system", "user", "assistant", "tool", "assistant"])
        asked = example["messages"][2]
        self.assertEqual(asked["tool_calls"][0]["function"], {"name": "read_file", "arguments": {"path": "app/calc.py"}})
        self.assertEqual(asked["reasoning_content"], "look first")
        self.assertEqual(example["messages"][3]["tool_call_id"], asked["tool_calls"][0]["id"])
        self.assertTrue(example["messages"][3]["content"].startswith("TOOL RESULT read_file:\n"))
        self.assertIn("read_file", [t["function"]["name"] for t in example["tool_specs"]])
        self.assertEqual(example["task_kind"], "qa")

    def test_a_verified_change_gives_a_plan_and_a_work_example(self):
        agent = self._agent([logged(READ), logged(PLAN), logged(READ), logged(EDIT), say("Added sub.")])
        ledger = agent.plan(PATCH_GOAL)
        with patch.object(verify, "run", lambda ctx, changed: PASS):
            agent.approve(ledger.id)
            agent.execute(ledger.id)
        found = ledger_traj.extract(self.project)
        by_label = {e["label"]: e for e in found["candidates"]}
        self.assertEqual(sorted(by_label), ["package P1", "plan"], found["stats"])
        self.assertEqual(by_label["plan"]["messages"][-1]["tool_calls"][0]["function"]["name"], "submit_plan")
        self.assertEqual(by_label["package P1"]["answer"], "Added sub.")
        self.assertEqual({e["task_kind"] for e in found["candidates"]}, {"patch"})

    def test_a_call_without_a_logged_result_is_not_clean(self):
        events = [{"type": "trace", "kind": "phase_start", "phase": "plan", "system": "s", "messages": [{"content": "q"}]},
                  {"type": "trace", "kind": "model", "reply": "", "raw": {"message": {"tool_calls": [{"function": {"name": "grep", "arguments": {}}}]}}},
                  {"type": "trace", "kind": "model", "reply": "done"}, {"type": "trace", "kind": "phase_end", "result": "final"}]
        [phase] = trajectory.phases(events)
        self.assertFalse(phase["clean"])

    def test_a_sub_phase_does_not_take_over_its_parent(self):
        start = {"type": "trace", "kind": "phase_start", "system": "s", "messages": [{"content": "q"}]}
        end = {"type": "trace", "kind": "phase_end", "result": "final"}
        events = [{**start, "phase": "plan"}, {**start, "phase": "sub"}, {"type": "trace", "kind": "model", "reply": "inner"}, end,
                  {"type": "trace", "kind": "model", "reply": "outer"}, end]
        parent, child = trajectory.phases(events)
        self.assertEqual((parent["messages"][-1]["content"], child["messages"][-1]["content"]), ("outer", "inner"))
        self.assertTrue(parent["clean"] and child["clean"])


class EditFileCheckTest(TrajRepo):
    def test_single_file_edits_count_as_the_tasks_own_writes(self):
        rows = [{"tool": "read_file", "ok": True, "result": {"path": "app/calc.py", "sha": "before"}},
                {"tool": "edit_file", "ok": True, "result": {"path": "app/calc.py", "state": "written", "sha": "after"}},
                {"tool": "write_file", "ok": True, "result": {"path": "app/new.py", "state": "written", "sha_before": None, "sha": "made"}}]
        self.assertEqual(check.task_wrote(rows), {"app/calc.py": {"after"}, "app/new.py": {"made"}})
        self.assertEqual(check.first_seen(rows), {"app/calc.py": "before", "app/new.py": None})
