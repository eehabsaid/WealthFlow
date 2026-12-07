"""A crash resumes from the last saved step, but only for the SAME run (same examples, same settings)."""

import os
import tempfile

from django.test import SimpleTestCase

from ai.training.trainer import resume


def make_step(folder: str, number: int) -> str:
    path = os.path.join(folder, f"checkpoint-{number}")
    os.makedirs(path)
    with open(os.path.join(path, "trainer_state.json"), "w", encoding="utf-8") as fh:
        fh.write("{}")
    return path


class ResumeTest(SimpleTestCase):
    def cfg(self, text="a\n", **extra):
        path = os.path.join(tempfile.mkdtemp(), "train.jsonl")
        with open(path, "w", encoding="utf-8") as fh:
            fh.write(text)
        return {"train_file": path, "epochs": 2, "max_seq_length": 16384, **extra}

    def test_the_fingerprint_changes_with_the_examples_or_the_settings(self):
        base = resume.fingerprint(self.cfg())
        self.assertEqual(base, resume.fingerprint(self.cfg()))
        self.assertNotEqual(base, resume.fingerprint(self.cfg(text="b\n")))
        self.assertNotEqual(base, resume.fingerprint(self.cfg(epochs=3)))

    def test_a_new_run_has_nothing_to_resume_and_marks_the_folder(self):
        folder = os.path.join(tempfile.mkdtemp(), "checkpoints")
        self.assertIsNone(resume.latest_checkpoint(folder, "run-a", lambda line: None))
        self.assertTrue(os.path.isfile(os.path.join(folder, resume.FINGERPRINT_FILE)))

    def test_the_same_run_resumes_from_its_newest_saved_step(self):
        folder = tempfile.mkdtemp()
        resume.latest_checkpoint(folder, "run-a", lambda line: None)
        make_step(folder, 10)
        newest = make_step(folder, 20)
        os.makedirs(os.path.join(folder, "checkpoint-30"))   # half written: no trainer_state.json, never used
        self.assertEqual(resume.latest_checkpoint(folder, "run-a", lambda line: None), newest)

    def test_steps_of_another_run_are_removed_and_not_used(self):
        folder = tempfile.mkdtemp()
        resume.latest_checkpoint(folder, "old-run", lambda line: None)
        old = make_step(folder, 20)
        logged = []
        self.assertIsNone(resume.latest_checkpoint(folder, "new-run", logged.append))
        self.assertFalse(os.path.exists(old))
        self.assertTrue(logged)
        self.assertIsNone(resume.latest_checkpoint(folder, "new-run", logged.append))
