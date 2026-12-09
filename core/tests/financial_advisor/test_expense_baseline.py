from datetime import date

from django.contrib.auth import get_user_model
from django.test import TestCase

from core.models import Expense
from core.services.financial_advisor.shared import get_expense_baseline


class ExpenseBaselineTests(TestCase):
    def setUp(self):
        self.owner = get_user_model().objects.create_user("baseline_u", password="x")

    def _add(self, when, amount, source=""):
        Expense.objects.create(
            owner=self.owner, date=when, year=when.year, month=when.month, amount=amount, amount_base=amount, source_type=source,
            source_id=None if not source else Expense.objects.count() + 1,
        )

    def test_no_history_is_zero(self):
        result = get_expense_baseline(self.owner, date(2026, 12, 9))
        self.assertEqual((result.amount, result.months_used, result.basis), (0.0, 0, "none"))

    def test_three_full_months_zero_month_counts_and_exclusions(self):
        self._add(date(2026, 9, 1), 300)
        self._add(date(2026, 11, 10), 600)
        self._add(date(2026, 11, 12), 5000, "asset_renovation")
        self._add(date(2026, 12, 2), 9999)  # current month is not a full month
        result = get_expense_baseline(self.owner, date(2026, 12, 9))
        self.assertEqual(result.months_used, 3)
        self.assertEqual(result.amount, 300.0)  # (300 + 0 + 600) / 3

    def test_fewer_full_months_uses_available(self):
        self._add(date(2026, 11, 1), 900)
        result = get_expense_baseline(self.owner, date(2026, 12, 9))
        self.assertEqual((result.months_used, result.amount), (1, 900.0))

    def test_only_current_month_is_prorated(self):
        self._add(date(2026, 12, 2), 90)
        result = get_expense_baseline(self.owner, date(2026, 12, 9))
        self.assertEqual(result.basis, "prorated_current")
        self.assertEqual(result.amount, round(90 / 9 * 31, 2))
