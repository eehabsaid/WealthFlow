"""One AI answer must compute each advisor service at most once (advisor_batch caching)."""

from __future__ import annotations

from collections import Counter
from unittest import mock

from django.contrib.auth import get_user_model
from django.test import TestCase

from ai.services.context_builder_service import service as svc_module
from ai.services.context_builder_service.service import ContextBuilderService


class ContextBuilderSingleCalcTests(TestCase):
    def setUp(self):
        self.user = get_user_model().objects.create_user("ctx_calc_u", password="x")

    def test_each_advisor_service_is_computed_at_most_once_per_answer(self):
        calls = Counter()

        def fake_payload(key, user):
            calls[key] += 1
            return {"key": key, "value": 1}

        with mock.patch.object(
            svc_module, "get_financial_advisor_payload", side_effect=fake_payload
        ):
            ContextBuilderService().assemble_messages(
                "How is my net worth and cash flow looking, and what goals should I set?",
                user=self.user,
            )

        self.assertTrue(calls, "expected at least one advisor service to be requested")
        for key, n in calls.items():
            self.assertLessEqual(
                n, 1, f"advisor service '{key}' was computed {n} times in one answer"
            )
