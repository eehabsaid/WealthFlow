"""The recorded Agent runs live in a file: create/query/update/delete, ids, crash-safety, parallel writers, user deletion."""

from __future__ import annotations

from threading import Thread

from django.apps import apps
from django.contrib.auth import get_user_model
from django.db import connection
from django.test import TestCase

from ai.training.models import AgentTrace
from ai.training.trace_store import file_io
from ai.training.trace_store.testing import TraceStoreIsolation


class StoreTest(TraceStoreIsolation, TestCase):
    def setUp(self):
        super().setUp()
        self.user = get_user_model().objects.create_user("store_user", password="x")

    def test_create_assigns_growing_ids_and_one_line_per_run(self):
        a = AgentTrace.objects.create(owner=self.user, question="q1")
        b = AgentTrace.objects.create(owner=self.user, question="q2")
        self.assertEqual((a.pk, b.pk), (1, 2))
        with open(file_io.store_path(), encoding="utf-8") as fh:
            self.assertEqual(len(fh.read().splitlines()), 2)
        self.assertEqual(AgentTrace.objects.get(pk=2).question, "q2")
        self.assertEqual(AgentTrace.objects.get(pk=2).owner_id, self.user.pk)
        self.assertEqual(AgentTrace.objects.get(pk=2).owner, self.user)
        self.assertIsNone(AgentTrace.objects.create(question="no owner").owner)

    def test_default_order_is_newest_first_and_order_by_works(self):
        for i in range(3):
            AgentTrace.objects.create(owner=self.user, case_key=f"k{i}", attempt=3 - i, question="q")
        self.assertEqual(AgentTrace.objects.first().case_key, "k2")
        self.assertEqual([t.attempt for t in AgentTrace.objects.order_by("attempt")], [1, 2, 3])
        self.assertEqual([t.case_key for t in AgentTrace.objects.order_by("-case_key", "id")], ["k2", "k1", "k0"])

    def test_filter_exclude_in_and_owner(self):
        other = get_user_model().objects.create_user("other_user", password="x")
        AgentTrace.objects.create(owner=self.user, source="generated", case_key="a", question="q", verdict="kept")
        AgentTrace.objects.create(owner=self.user, source="eval", case_key="b", question="q")
        AgentTrace.objects.create(owner=other, source="generated", case_key="a", question="q")
        self.assertEqual(AgentTrace.objects.filter(owner=self.user).exclude(source="eval").count(), 1)
        self.assertEqual(AgentTrace.objects.filter(case_key__in=["a", "b"]).count(), 3)
        self.assertEqual(AgentTrace.objects.filter(owner=other, case_key="a").count(), 1)
        self.assertEqual(AgentTrace.objects.filter(verdict="kept").count(), 1)
        with self.assertRaises(ValueError):
            AgentTrace.objects.filter(case_key__startswith="a")

    def test_get_errors_and_exists(self):
        with self.assertRaises(AgentTrace.DoesNotExist):
            AgentTrace.objects.get(pk=5)
        AgentTrace.objects.create(owner=self.user, question="q")
        AgentTrace.objects.create(owner=self.user, question="q")
        self.assertTrue(AgentTrace.objects.filter(pk=1).exists())
        with self.assertRaises(Exception):
            AgentTrace.objects.get(question="q")

    def test_save_updates_only_the_named_fields_and_bulk_update_rewrites_once(self):
        t = AgentTrace.objects.create(owner=self.user, question="q", answer="keep")
        t.verdict, t.drop_reasons, t.answer = "dropped", ["why"], "ignored"
        t.save(update_fields=["verdict", "drop_reasons"])
        got = AgentTrace.objects.get(pk=t.pk)
        self.assertEqual((got.verdict, got.drop_reasons, got.answer), ("dropped", ["why"], "keep"))
        two = [AgentTrace.objects.create(owner=self.user, question=f"x{i}") for i in range(2)]
        for x in two:
            x.verdict = "kept"
        self.assertEqual(AgentTrace.objects.bulk_update(two, ["verdict"]), 2)
        self.assertEqual(AgentTrace.objects.filter(verdict="kept").count(), 2)

    def test_delete_one_and_many(self):
        for i in range(4):
            AgentTrace.objects.create(owner=self.user, source="eval" if i % 2 else "chat", question="q")
        AgentTrace.objects.get(pk=1).delete()
        self.assertEqual(AgentTrace.objects.filter(source="eval").delete(), 2)
        self.assertEqual([t.pk for t in AgentTrace.objects.all()], [3])
        AgentTrace.objects.all().delete()
        self.assertEqual(AgentTrace.objects.count(), 0)

    def test_values_roundtrip_unicode_and_json_fields(self):
        t = AgentTrace.objects.create(owner=self.user, question="كم المصروفات؟", tools=[{"type": "function"}], expected={"values": ["3"]},
                                      steps=[{"tool": "app_data_query", "arguments": {"model": "Expense"}, "result": "{}"}], elapsed_s=1.5)
        got = AgentTrace.objects.get(pk=t.pk)
        self.assertEqual((got.question, got.tools, got.expected, got.steps[0]["tool"], got.elapsed_s), ("كم المصروفات؟", [{"type": "function"}], {"values": ["3"]}, "app_data_query", 1.5))
        self.assertIsNotNone(got.created_at.year)

    def test_unreadable_line_is_skipped_not_fatal(self):
        AgentTrace.objects.create(owner=self.user, question="ok")
        with open(file_io.store_path(), "a", encoding="utf-8") as fh:
            fh.write('{"id": 9, "question": "half written')
        self.assertEqual(AgentTrace.objects.count(), 1)
        self.assertEqual(AgentTrace.objects.create(owner=self.user, question="next").pk, 2)

    def test_ids_continue_after_the_last_line_even_when_the_file_is_big(self):
        AgentTrace.objects.create(owner=self.user, question="x" * 200000)
        AgentTrace.objects.create(owner=self.user, question="y")
        self.assertEqual(file_io.last_id(file_io.store_path()), 2)

    def test_parallel_writers_lose_nothing_and_never_repeat_an_id(self):
        def work():
            for _ in range(15):
                file_io.append_row({"owner_id": None, "question": "q"})
        threads = [Thread(target=work) for _ in range(4)]
        [t.start() for t in threads]
        [t.join() for t in threads]
        ids = [r["id"] for r in file_io.read_rows()]
        self.assertEqual((len(ids), len(set(ids))), (60, 60))

    def test_deleting_a_user_removes_that_users_runs_only(self):
        other = get_user_model().objects.create_user("keeps_runs", password="x")
        AgentTrace.objects.create(owner=self.user, question="mine")
        AgentTrace.objects.create(owner=other, question="theirs")
        self.user.delete()
        self.assertEqual([t.question for t in AgentTrace.objects.all()], ["theirs"])

    def test_no_database_table_any_more(self):
        self.assertNotIn("ai_training_agenttrace", connection.introspection.table_names())
        self.assertNotIn("AgentTrace", [m.__name__ for m in apps.get_app_config("ai_training").get_models()])
