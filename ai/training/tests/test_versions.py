from __future__ import annotations

import json
import os
import tempfile
from unittest.mock import patch

from django.contrib.auth import get_user_model
from django.core.management import call_command
from django.core.management.base import CommandError
from django.test import SimpleTestCase, TestCase

from ai.training.models import AgentTrace
from ai.training.trace_store.testing import TraceStoreIsolation
from ai.training.services import versions
from ai.training.services.versions import runs, store, train
from ai.training.services.versions.cleaning import figure_from_nowhere


def example(text: str) -> dict:
    return {"messages": [{"role": "user", "content": text}, {"role": "assistant", "content": "answer " + text}]}


def make_run(work: str, folder: str, model: str, lines: list[dict] | None = None) -> None:
    path = os.path.join(work, folder)
    os.makedirs(os.path.join(path, "out", "adapter"))
    for name, text in (("run_config.json", json.dumps({"new_model": model})), (os.path.join("out", "result.json"), "{}"),
                       ("train.jsonl", "".join(json.dumps(row) + "\n" for row in lines or []))):
        with open(os.path.join(path, name), "w", encoding="utf-8") as fh:
            fh.write(text)


class VersionTest(SimpleTestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.work = folder.name
        self.settings = {**versions.load_settings(), "work_dir": self.work, "min_traces": 2}
        self.base = self.settings["name_prefix"]
        make_run(self.work, "run-wealthflow", self.base)
        make_run(self.work, "run-wealthflow-v2", self.base, [example("old")])
        self.folder = versions.version_dir(self.settings)

    def _save(self, *texts):
        rows = {store.line_key(example(t)): {"key": store.line_key(example(t)), "source": "chat", "decision": "approved",
                                             "example": example(t)} for t in texts}
        versions.save_store(self.folder, rows)

    def _train(self, current, **options):
        with patch("ai.training.services.pipeline.current_model", return_value=current):
            return versions.train_next(self.settings, log=lambda _: None, **options)

    def test_continues_from_the_model_in_settings_and_numbers_the_next_one(self):
        found = runs.finished_runs(self.settings)
        source = runs.source_run(found, self.base)
        self.assertEqual(source.number, 2)
        cfg = runs.new_config(self.settings, found, source)
        self.assertEqual(cfg.new_model, self.base + "-v3")
        self.assertEqual(cfg.initial_adapter_dir, source.adapter)
        make_run(self.work, "run-wealthflow-v3", self.base + "-v3")
        found = runs.finished_runs(self.settings)
        rejected = runs.new_config(self.settings, found, runs.source_run(found, self.base))
        self.assertEqual((rejected.new_model, rejected.initial_adapter_dir), (self.base + "-v4", source.adapter))

    def test_a_model_without_a_training_folder_is_refused(self):
        with self.assertRaises(ValueError):
            self._train("some-other-model")

    def test_dataset_is_the_earlier_data_plus_only_new_approved_examples(self):
        self._save("old", "new")
        found = runs.finished_runs(self.settings)
        target, new, older, removed = train.write_dataset(found[-1], self.folder)
        with open(target, encoding="utf-8") as fh:
            lines = [json.loads(line) for line in fh]
        self.assertEqual((new, older, removed, lines), (1, 1, 0, [example("old"), example("new")]))

    def test_a_figure_stated_without_a_lookup_is_removed(self):
        def said(question, answer, *between):
            return {"messages": [{"role": "user", "content": question}, *between, {"role": "assistant", "content": answer}]}
        self.assertTrue(figure_from_nowhere(said("What are my certificates worth?", "They are 2,400,000.00.")))
        self.assertFalse(figure_from_nowhere(said("What are my certificates worth?", "They are 2,400,000.00.",
                                                  {"role": "tool", "content": "2400000"})))
        self.assertFalse(figure_from_nowhere(said("Is 1,000.00 a lot?", "1,000.00 is the amount you gave.")))
        self.assertFalse(figure_from_nowhere(said("What does `rate.py` return?", "It returns 1.00.")))

    def test_too_few_new_examples_trains_nothing(self):
        self._save("one")
        with patch("ai.training.services.train_stage.run_prepared") as prepared:
            self.assertEqual(self._train(self.base)["status"], "too_few")
        prepared.assert_not_called()

    def test_enough_examples_trains_then_registers_the_new_name(self):
        self._save("one", "two")
        with patch("ai.training.services.train_stage.run_prepared", return_value={"status": "trained"}) as prepared, \
                patch("ai.training.services.versions.train._register", return_value="registered") as register:
            result = self._train(self.base)
        self.assertEqual(result, {"status": "registered", "model": self.base + "-v3"})
        self.assertEqual(prepared.call_args.args[2:4], (2, self.base))
        self.assertEqual(register.call_args.args[1], self.base)

    def test_a_trained_but_unregistered_version_is_only_registered(self):
        make_run(self.work, "run-wealthflow-v3", self.base + "-v3")
        with patch("ai.training.services.train_stage.run_prepared") as prepared, \
                patch("ai.training.services.versions.train._register", return_value="registered"):
            self.assertEqual(self._train(self.base)["model"], self.base + "-v3")
        prepared.assert_not_called()

    def test_review_saves_each_answer_and_stops_on_q(self):
        rows = {str(n): {"key": str(n), "source": "chat", "decision": "pending", "example": example(str(n))} for n in range(4)}
        versions.save_store(self.folder, rows)
        replies = iter(["y", "n", "", "q"])
        versions.review(self.folder, ask=lambda _: next(replies), log=lambda _: None)
        self.assertEqual([row["decision"] for row in versions.load_store(self.folder).values()],
                         ["approved", "rejected", "pending", "pending"])

    def test_unknown_stage_is_refused(self):
        with self.assertRaises(CommandError):
            call_command("ai_next_version", "--stages", "publish")


class CollectTest(TraceStoreIsolation, TestCase):
    def test_judged_runs_are_approved_chats_wait_and_survive_an_emptied_table(self):
        user = get_user_model().objects.create_user("owner", password="x")
        AgentTrace.objects.create(owner=user, source=AgentTrace.SOURCE_GENERATED, case_key="a", question="q1", answer="a1", verdict=AgentTrace.KEPT)
        AgentTrace.objects.create(owner=user, source=AgentTrace.SOURCE_CHAT, question="q2", answer="a2")
        AgentTrace.objects.create(owner=user, source=AgentTrace.SOURCE_EVAL, question="q3", answer="a3")
        with tempfile.TemporaryDirectory() as folder, \
                patch("ai.services.coding.training.ledger_traj.extract", return_value={"candidates": []}):
            first = versions.collect(user, folder, log=lambda _: None)
            AgentTrace.objects.all().delete()
            second = versions.collect(user, folder, log=lambda _: None)
        self.assertEqual(first, {"approved": 1, "pending": 1})
        self.assertEqual(second, first)
