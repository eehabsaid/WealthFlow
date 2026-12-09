"""The working copy every batch task runs in, and the real command line against a fake Ollama. Only the model is a fake."""

import json
import subprocess
import tempfile
import threading
from pathlib import Path

from ai.dev_agent.tests import fake_env
from ai.dev_agent.tests.fakes import final
from ai.services.coding.training import loop_snapshot, traj_batch
from ai.tests.coding.traj_helper import QA_GOAL, READ, TrajRepo


class SnapshotTests(TrajRepo):
    def test_a_plain_folder_is_copied_without_history_or_notes_and_the_model_is_pinned_alone(self):
        (self.root / "coding_agent/tasks/old").mkdir(parents=True)
        (self.root / "coding_agent/tasks/old/ledger.json").write_text("{}", encoding="utf-8")
        (self.root / "coding_agent/memory").mkdir()
        (self.root / "coding_agent/memory/notes.md").write_text("the answer to a held-out task", encoding="utf-8")
        self.write("coding_agent/agent_settings.json", json.dumps({"provider": "anthropic", "model": "x", "context_window": 20000, "reserve_tokens": 5000}))
        dest = Path(tempfile.mkdtemp()) / "snap"
        info = loop_snapshot.snapshot(self.root, dest)
        self.assertEqual(info["git"], False)
        self.assertTrue((dest / "app/calc.py").is_file() and (dest / "coding_agent/config.json").is_file())
        self.assertFalse((dest / "coding_agent/tasks").exists() or (dest / "coding_agent/memory").exists())
        work = loop_snapshot.fresh_copy(dest, Path(tempfile.mkdtemp()) / "work")
        saved = loop_snapshot.pin_model(work, "qwen3.8:27b-recovery")
        self.assertEqual((saved["provider"], saved["model"], saved["context_window"], saved["reserve_tokens"]), ("ollama", "qwen3.8:27b-recovery", 20000, 5000))
        self.assertEqual(json.loads((self.root / "coding_agent/agent_settings.json").read_text(encoding="utf-8"))["model"], "x", "your own settings are never touched")

    def test_a_git_repo_is_copied_as_it_is_on_disk_now_with_history_so_the_git_tool_works(self):
        repo = Path(tempfile.mkdtemp())

        def git(*args):
            return subprocess.run(["git", "-c", "user.name=t", "-c", "user.email=t@example.com", *args], cwd=repo, check=True, capture_output=True, text=True).stdout

        def put(rel, text):
            (repo / rel).parent.mkdir(parents=True, exist_ok=True)
            (repo / rel).write_text(text, encoding="utf-8")

        git("init", "-q")
        for rel, text in {"a.py": "one\n", "b.py": "two\n", ".gitignore": "ignored.txt\ncoding_agent/tasks/\n", "coding_agent/memory/notes.md": "lessons\n"}.items():
            put(rel, text)
        git("add", "."), git("commit", "-q", "-m", "first")
        put("a.py", "one changed\n")
        put("c.py", "untracked\n")
        put("ignored.txt", "never copied\n")
        put("coding_agent/tasks/x/ledger.json", "{}")
        (repo / "b.py").unlink()
        dest = Path(tempfile.mkdtemp()) / "snap"
        info = loop_snapshot.snapshot(repo, dest)
        self.assertEqual(info["git"], True)
        self.assertEqual((dest / "a.py").read_text(encoding="utf-8"), "one changed\n")
        self.assertTrue((dest / "c.py").is_file())
        self.assertFalse(any((dest / rel).exists() for rel in ("b.py", "ignored.txt", "coding_agent/tasks", "coding_agent/memory")))
        status = subprocess.run(["git", "status", "--porcelain"], cwd=dest, capture_output=True, text=True, check=True).stdout
        self.assertIn(" M a.py", status)
        self.assertIn("?? c.py", status)
        self.assertIn(" D b.py", status)
        self.assertEqual(git("log", "--format=%s").strip(), "first")
        self.assertEqual((repo / "a.py").read_text(encoding="utf-8"), "one changed\n")


class RealCommandLineTests(TrajRepo):
    def serve(self, script):
        server = fake_env.serve(script)
        threading.Thread(target=server.serve_forever, daemon=True).start()
        self.addCleanup(server.shutdown)
        self.write("coding_agent/agent_settings.json", json.dumps({"provider": "ollama", "model": "fake", "providers": {"ollama": {"base_url": f"http://127.0.0.1:{server.server_address[1]}"}}}))
        out = Path(tempfile.mkdtemp())
        loop_snapshot.snapshot(self.root, out / "snap")
        (out / "coding_agent/tasks").mkdir(parents=True)
        return out

    def test_the_real_command_line_answers_a_question_through_a_fake_ollama(self):
        out = self.serve([READ, final("add returns a + b (app/calc.py)")])
        task = {"id": "a-qa", "kind": "qa", "goal": QA_GOAL, "answer": "add returns a + b (app/calc.py)"}
        row = traj_batch.run_one(task, out / "snap", out, out, "some-model:latest", traj_batch.run_cli, 120)
        self.assertEqual((row["success"], row["status"], row["tool_calls"], row["returncode"]), (True, "answered", 1, 0), row)
        self.assertGreater(row["seconds"], 0)
        saved = json.loads((out / "coding_agent/tasks" / row["folder"] / "ledger.json").read_text(encoding="utf-8"))
        self.assertEqual(saved["goal"], QA_GOAL)

    def test_a_model_that_never_answers_is_cut_off_at_the_timeout_and_reported(self):
        out = self.serve([{"hang": True}])
        task = {"id": "a-qa", "kind": "qa", "goal": QA_GOAL, "answer": ""}
        row = traj_batch.run_one(task, out / "snap", out, out, "m", traj_batch.run_cli, 4)
        self.assertEqual((row["success"], row["timed_out"], row["why"]), (False, True, "timed out"))
        self.assertLess(row["seconds"], 30)
