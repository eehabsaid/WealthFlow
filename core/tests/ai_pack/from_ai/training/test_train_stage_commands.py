"""Training stage tests: command stages, dry stats and failure explanations."""


import os
import tempfile
from io import StringIO
from unittest.mock import patch

from django.core.management import CommandError, call_command
from django.test import SimpleTestCase

from ai.training.services import pipeline, train_stage
from ai.models import AISetting

from .train_stage_support import MODEL, StageBase


class CommandStagesTest(StageBase):
    def call(self, *args):
        out = StringIO()
        call_command("ai_training", "--user", "train_user", "--out", tempfile.mkdtemp(), *args, stdout=out)
        return out.getvalue()

    def test_the_command_only_collects_and_never_trains_or_switches_the_model(self):
        with patch.object(train_stage, "run_prepared") as train, patch.object(pipeline, "collect", return_value={}) as collect:
            text = self.call()
        collect.assert_called_once()
        train.assert_not_called()
        self.assertEqual(AISetting.get("ai_model", "", user=None), MODEL)
        self.assertIn("Files: ", text)

    def test_the_old_stages_are_refused_and_point_to_the_next_version_command(self):
        for stage in ("train", "evaluate"):
            with self.assertRaisesRegex(CommandError, "ai_next_version"):
                self.call("--stages", stage)


class DryStatsTest(StageBase):
    def stats(self, tokenizer_module):
        from ai.training.tests.fakes import messages, write_jsonl
        path = os.path.join(tempfile.mkdtemp(), "t.jsonl")
        write_jsonl(path, [{"messages": messages(), "tools": []}, {"messages": messages(result="word " * 500), "tools": []}])
        lines = []
        with patch.dict("sys.modules", {"transformers": tokenizer_module}):
            train_stage.dry_stats(self.cfg.__class__(**{**self.cfg.as_dict(), "max_seq_length": 100}), path, lines.append)
        return "\n".join(lines)

    def test_counts_with_the_models_tokenizer(self):
        from types import SimpleNamespace
        from ai.training.tests.fakes import FakeTokenizer
        module = SimpleNamespace(AutoTokenizer=SimpleNamespace(from_pretrained=lambda path: FakeTokenizer()))
        self.assertIn("1 of 2 examples fit 100 tokens (too long: 1", self.stats(module))

    def test_a_problem_is_reported_not_raised(self):
        from types import SimpleNamespace

        def boom(path):
            raise OSError("no tokenizer files")
        self.assertIn("Length check skipped: OSError", self.stats(SimpleNamespace(AutoTokenizer=SimpleNamespace(from_pretrained=boom))))


class FailureExplainedTest(SimpleTestCase):
    def test_a_stopped_training_says_why_in_plain_words(self):
        text = train_stage.explain({"status": "training_failed", "gguf": "", "exit_code": 137})
        self.assertIn("NOT FINISHED", text)
        self.assertIn("exit code 137", text)
        self.assertIn("ran out of memory", text)
        self.assertEqual(train_stage.explain({"status": "trained", "gguf": "x"}), "")
