from datetime import date

from django.contrib.auth import get_user_model
from django.test import TestCase

from core.models import Budget, BudgetPeriodSnapshot, Currency, Expense, ExpenseCategory
from core.services.budgets.history_service import BudgetHistoryService

User = get_user_model()


class BudgetHistoryServiceTest(TestCase):
    def setUp(self):
        self.user = User.objects.create_user(username="history_owner", password="pass12345")
        self.egp = Currency.objects.create(code="EGP", symbol="EGP", name="Egyptian Pound")
        self.category = ExpenseCategory.objects.create(owner=self.user, name="QA History", icon="🍔")
        self.budget = Budget.objects.create(
            owner=self.user, name="Food", category=self.category, period="monthly",
            amount=1000, currency=self.egp, amount_base=1000,
        )
        # Created in September 2026, so September, October and November are all covered.
        Budget.objects.filter(pk=self.budget.pk).update(created_at="2026-09-10T08:00:00Z")
        self.budget.refresh_from_db()

    def _expense(self, day, amount):
        Expense.objects.create(
            owner=self.user, date=day, year=day.year, month=day.month,
            category=self.category, amount=amount, amount_base=amount, currency=self.egp,
        )

    def _snapshot(self, period_start):
        return BudgetPeriodSnapshot.objects.get(owner=self.user, budget=self.budget, period_start=period_start)

    def test_sync_creates_one_snapshot_per_month_since_creation(self):
        BudgetHistoryService.sync(self.user, today=date(2026, 11, 30))
        starts = sorted(BudgetPeriodSnapshot.objects.values_list("period_start", flat=True))
        self.assertEqual(starts, [date(2026, 9, 1), date(2026, 10, 1), date(2026, 11, 1)])

    def test_snapshot_holds_limit_and_spent_for_the_period(self):
        self._expense(date(2026, 10, 5), 300)
        self._expense(date(2026, 10, 28), 450)
        self._expense(date(2026, 11, 2), 999)
        BudgetHistoryService.sync(self.user, today=date(2026, 11, 30))
        october = self._snapshot(date(2026, 10, 1))
        self.assertEqual(float(october.limit_base), 1000)
        self.assertEqual(float(october.spent_base), 750)
        self.assertEqual(october.period_end, date(2026, 10, 31))
        self.assertTrue(october.is_final)
        self.assertTrue(october.is_estimated)

    def test_current_period_follows_budget_edits(self):
        BudgetHistoryService.sync(self.user, today=date(2026, 11, 10))
        self.budget.amount_base = 1500
        self.budget.save()
        BudgetHistoryService.sync(self.user, today=date(2026, 11, 10))
        november = self._snapshot(date(2026, 11, 1))
        self.assertEqual(float(november.limit_base), 1500)
        self.assertFalse(november.is_final)
        self.assertFalse(november.is_estimated)

    def test_closed_period_is_frozen_after_it_ends(self):
        BudgetHistoryService.sync(self.user, today=date(2026, 10, 15))
        self._expense(date(2026, 10, 20), 100)
        BudgetHistoryService.sync(self.user, today=date(2026, 11, 3))
        october = self._snapshot(date(2026, 10, 1))
        self.assertEqual(float(october.limit_base), 1000)
        self.assertEqual(float(october.spent_base), 100)
        self.assertTrue(october.is_final)
        self.budget.amount_base = 5000
        self.budget.save()
        self._expense(date(2026, 10, 25), 500)
        BudgetHistoryService.sync(self.user, today=date(2026, 11, 20))
        october.refresh_from_db()
        self.assertEqual(float(october.limit_base), 1000)
        self.assertEqual(float(october.spent_base), 100)

    def test_period_seen_before_it_ended_is_not_estimated(self):
        BudgetHistoryService.sync(self.user, today=date(2026, 10, 15))
        self.assertFalse(self._snapshot(date(2026, 10, 1)).is_estimated)
        BudgetHistoryService.sync(self.user, today=date(2026, 11, 3))
        october = self._snapshot(date(2026, 10, 1))
        self.assertTrue(october.is_final)
        self.assertFalse(october.is_estimated)

    def test_history_survives_budget_deletion(self):
        BudgetHistoryService.sync(self.user, today=date(2026, 11, 30))
        self.budget.delete()
        remaining = BudgetPeriodSnapshot.objects.filter(owner=self.user, budget__isnull=True)
        self.assertEqual(remaining.count(), 3)
        self.assertEqual(remaining.first().budget_name, "Food")

    def test_history_returns_month_snapshots_and_available_months(self):
        self._expense(date(2026, 10, 5), 300)
        data = BudgetHistoryService.history(self.user, 2026, 10, today=date(2026, 11, 30))
        self.assertEqual(data["month"], "2026-10")
        self.assertEqual(len(data["snapshots"]), 1)
        self.assertEqual(data["snapshots"][0]["spent_base"], 300)
        self.assertEqual(data["snapshots"][0]["percent_used"], 30.0)
        self.assertEqual(data["available_months"], ["2026-11", "2026-10", "2026-09"])

    def test_history_rows_carry_the_alert_threshold(self):
        self.budget.alert_threshold_percent = 70
        self.budget.save()
        data = BudgetHistoryService.history(self.user, 2026, 10, today=date(2026, 11, 30))
        self.assertEqual(data["snapshots"][0]["alert_threshold_percent"], 70)

    def test_threshold_defaults_to_80_after_budget_deletion(self):
        BudgetHistoryService.sync(self.user, today=date(2026, 11, 30))
        self.budget.delete()
        row = BudgetPeriodSnapshot.objects.filter(owner=self.user, budget__isnull=True).first()
        self.assertEqual(row.to_dict()["alert_threshold_percent"], 80)

    def test_history_is_scoped_to_owner(self):
        other = User.objects.create_user(username="history_other", password="pass12345")
        BudgetHistoryService.sync(self.user, today=date(2026, 11, 30))
        data = BudgetHistoryService.history(other, 2026, 10, today=date(2026, 11, 30))
        self.assertEqual(data["snapshots"], [])
        self.assertEqual(data["available_months"], [])

    def test_weekly_and_yearly_budgets_use_their_own_periods(self):
        weekly = Budget.objects.create(owner=self.user, name="Weekly", period="weekly", amount=100, amount_base=100)
        yearly = Budget.objects.create(owner=self.user, name="Yearly", period="yearly", amount=900, amount_base=900)
        Budget.objects.filter(pk__in=[weekly.pk, yearly.pk]).update(created_at="2026-09-10T08:00:00Z")
        BudgetHistoryService.sync(self.user, today=date(2026, 11, 30))
        weekly_starts = BudgetPeriodSnapshot.objects.filter(budget=weekly).values_list("period_start", flat=True)
        self.assertTrue(all(start.weekday() == 0 for start in weekly_starts))
        self.assertEqual(list(BudgetPeriodSnapshot.objects.filter(budget=yearly).values_list("period_start", flat=True)), [date(2026, 1, 1)])
        self.assertGreater(BudgetPeriodSnapshot.objects.filter(budget=weekly).count(), 10)
