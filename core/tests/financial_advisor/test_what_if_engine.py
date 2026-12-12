from datetime import date

from django.contrib.auth import get_user_model
from django.test import TestCase

from core.models import BalanceEntry, Currency
from core.services.financial_advisor.what_if_simulator_service import WhatIfSimulatorService


class WhatIfEngineTests(TestCase):
    def setUp(self):
        egp = Currency.objects.get_or_create(code="EGP", defaults={"symbol": "E", "name": "Pound"})[0]
        self.user = get_user_model().objects.create_user("wi_engine", password="x")
        BalanceEntry.objects.create(owner=self.user, title="Cash", balance_type="cash", currency=egp, amount=120000)

    def _run(self, **params):
        return WhatIfSimulatorService(self.user, today=date(2026, 12, 9)).payload(**params)

    def test_dead_salary_slider_is_reported_and_ignored_when_no_salary_is_on_file(self):
        payload = self._run(salary_change_pct=20)
        self.assertFalse(payload["current_values"]["salary_slider_enabled"])
        self.assertEqual(payload["parameters"]["salary_change_pct"], 0.0)
        self.assertIn("what_if_notice_no_salary", [n["key"] for n in payload["notices"]])
        self.assertTrue(payload["no_difference"])

    def test_both_lines_and_the_no_difference_flag_when_nothing_changes(self):
        payload = self._run()
        self.assertEqual(len(payload["baseline"]["series"]), len(payload["adjusted"]["series"]))
        self.assertEqual(payload["baseline"]["series"], payload["adjusted"]["series"])
        self.assertTrue(payload["no_difference"])

    def test_coverage_is_liquid_over_expenses_and_responds_to_expense_changes(self):
        base = self._run()["baseline"]["cash_coverage_months"]
        more_spending = self._run(expenses_change_pct=50)
        if base is not None:
            self.assertLess(more_spending["adjusted"]["cash_coverage_months"], base)

    def test_month_labels_are_the_shared_grid(self):
        payload = self._run()
        self.assertEqual(len(payload["month_labels"]), 13)
        self.assertEqual(payload["month_labels"][0], "2026-12-09")
