"""Trace file in the migration copy and in backup / restore (`files/agent_trace_store.jsonl`, legacy `79_agenttrace.json`)."""

from __future__ import annotations

import importlib
import io
import json
import os
import zipfile

from django.contrib.auth import get_user_model
from django.core.management import call_command
from django.test import TestCase

from ai.training.models import AgentTrace
from ai.training.trace_store import backup, file_io
from ai.training.trace_store.testing import TraceStoreIsolation


class MigrationCopyTest(TraceStoreIsolation, TestCase):
    def test_rows_of_the_old_table_are_copied_once_and_skipped_when_repeated(self):
        user = get_user_model().objects.create_user("old_owner", password="x")
        migration = importlib.import_module("ai.training.migrations.0002_agenttrace_to_file")

        class Row:
            def __init__(self, pk):
                self.pk, self.owner_id, self.source, self.case_key, self.attempt = pk, user.pk, "generated", f"k{pk}", 1
                self.question, self.hint, self.language, self.model_name, self.system_prompt = "q", "", "ar", "m", "SYS"
                self.tools, self.steps, self.answer, self.reason, self.expected = [], [], "a", "", {"values": ["1"]}
                self.verdict, self.drop_reasons, self.elapsed_s, self.created_at = "kept", [], 2.0, None

        class Rows(list):
            def using(self, _alias): return self
            def order_by(self, *_a): return self
            def iterator(self): return iter(self)

        class FakeApps:
            def get_model(self, *_a): return type("M", (), {"objects": Rows([Row(5), Row(7)])})

        class Schema:
            connection = type("C", (), {"alias": "default"})

        migration.copy_rows_to_file(FakeApps(), Schema)
        migration.copy_rows_to_file(FakeApps(), Schema)
        self.assertEqual([t.pk for t in AgentTrace.objects.order_by("id")], [5, 7])
        self.assertEqual(AgentTrace.objects.get(pk=5).expected, {"values": ["1"]})
        self.assertEqual(AgentTrace.objects.create(owner=user, question="new").pk, 8)


class BackupRestoreTest(TraceStoreIsolation, TestCase):
    def setUp(self):
        super().setUp()
        self.user = get_user_model().objects.create_user("backup_owner", password="x")
        AgentTrace.objects.create(owner=self.user, source="generated", case_key="a", question="q1", verdict="kept")
        AgentTrace.objects.create(owner=self.user, source="chat", question="q2")

    def make_backup(self, extra=()):
        out = io.StringIO()
        folder = os.path.dirname(file_io.store_path())
        call_command("backup_data", "--output", folder, "--filename", "t.wfbackup", *extra, stdout=out)
        return os.path.join(folder, "t.wfbackup"), out.getvalue()

    def test_backup_contains_the_file_with_a_checksum_and_the_table_is_gone_from_the_export_order(self):
        path, text = self.make_backup()
        with zipfile.ZipFile(path) as zf:
            self.assertIn(backup.ENTRY, zf.namelist())
            self.assertFalse([n for n in zf.namelist() if "agenttrace" in n])
            manifest = json.loads(zf.read("manifest.json"))
            self.assertEqual(manifest["row_counts"]["AgentTrace"], 2)
            self.assertIn(backup.ENTRY, manifest["checksums"])
        self.assertIn("AgentTrace (file)", text)

    def test_exclude_skips_the_file(self):
        path, _ = self.make_backup(("--exclude", "agenttrace"))
        with zipfile.ZipFile(path) as zf:
            self.assertNotIn(backup.ENTRY, zf.namelist())

    def test_restore_brings_back_runs_after_the_file_is_lost_and_does_not_double_them(self):
        path, _ = self.make_backup()
        os.remove(file_io.store_path())
        call_command("restore_data", path, stdout=io.StringIO())
        self.assertEqual(sorted(t.question for t in AgentTrace.objects.all()), ["q1", "q2"])
        self.assertEqual({t.owner_id for t in AgentTrace.objects.all()}, {self.user.pk})
        call_command("restore_data", path, stdout=io.StringIO())
        self.assertEqual(AgentTrace.objects.count(), 2)

    def test_restore_keeps_runs_recorded_after_the_backup_and_gives_new_ids(self):
        path, _ = self.make_backup()
        AgentTrace.objects.all().delete()
        AgentTrace.objects.create(owner=self.user, source="chat", question="newer")
        call_command("restore_data", path, stdout=io.StringIO())
        rows = sorted(AgentTrace.objects.all(), key=lambda t: t.pk)
        self.assertEqual([t.question for t in rows], ["newer", "q1", "q2"])
        self.assertEqual(len({t.pk for t in rows}), 3)

    def test_dry_run_writes_nothing_and_a_missing_user_is_reported_not_guessed(self):
        path, _ = self.make_backup()
        os.remove(file_io.store_path())
        call_command("restore_data", path, "--dry-run", stdout=io.StringIO())
        self.assertEqual(AgentTrace.objects.count(), 0)
        result = backup.restore_rows([{"id": 1, "question": "z", "__owner__username": "nobody_here"}])
        self.assertEqual(result, {"added": 0, "skipped": 0, "no_user": 1})

    def test_older_backup_with_the_table_entry_is_restored_into_the_file(self):
        row = {"id": 4, "owner_id": 999, "__owner__username": "backup_owner", "source": "generated", "case_key": "old", "attempt": 1,
               "question": "from table", "verdict": "kept", "created_at": "2026-10-01T10:00:00+00:00"}
        path, _ = self.make_backup()
        legacy = os.path.join(os.path.dirname(path), "legacy.wfbackup")
        with zipfile.ZipFile(path) as src, zipfile.ZipFile(legacy, "w") as dst:
            for name in src.namelist():
                if name != backup.ENTRY:
                    dst.writestr(name, src.read(name))
            dst.writestr(backup.LEGACY_TABLE_ENTRY, json.dumps({"model": "ai_training.AgentTrace", "count": 1, "rows": [row]}))
        os.remove(file_io.store_path())
        out = io.StringIO()
        call_command("restore_data", legacy, stdout=out)
        got = AgentTrace.objects.get(case_key="old")
        self.assertEqual((got.question, got.owner_id), ("from table", self.user.pk))
        self.assertNotIn("Unknown model", out.getvalue())
