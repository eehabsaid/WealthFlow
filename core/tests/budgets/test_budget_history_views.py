from datetime import date

from django.contrib.auth import get_user_model
from django.test import TestCase

from core.models import Budget, BudgetPeriodSnapshot, Currency

User = get_user_model()


class BudgetHistoryViewTest(TestCase):
    def setUp(self):
        self.user = User.objects.create_user(username="history_view_owner", password="pass12345")
        self.client.force_login(self.user)
        self.egp = Currency.objects.create(code="EGP", symbol="EGP", name="Egyptian Pound")
        self.budget = Budget.objects.create(
            owner=self.user, name="Monthly expenses", period="monthly",
            amount=15000, currency=self.egp, amount_base=15000,
        )
        Budget.objects.filter(pk=self.budget.pk).update(created_at="2026-10-02T06:00:00Z")

    def test_requires_authentication(self):
        self.client.logout()
        self.assertNotEqual(self.client.get("/api/budgets/history/?month=2026-10").status_code, 200)

    def test_budget_list_saves_history_snapshots(self):
        res = self.client.get("/api/budgets/")
        self.assertEqual(res.status_code, 200)
        self.assertTrue(BudgetPeriodSnapshot.objects.filter(owner=self.user, period_start=date(2026, 10, 1)).exists())

    def test_history_returns_requested_month(self):
        self.client.get("/api/budgets/")
        res = self.client.get("/api/budgets/history/?month=2026-10")
        self.assertEqual(res.status_code, 200)
        payload = res.json()
        self.assertEqual(payload["month"], "2026-10")
        self.assertEqual(len(payload["snapshots"]), 1)
        self.assertEqual(payload["snapshots"][0]["budget_name"], "Monthly expenses")
        self.assertEqual(payload["snapshots"][0]["limit_base"], 15000)
        self.assertIn("2026-10", payload["available_months"])

    def test_history_defaults_to_current_month(self):
        res = self.client.get("/api/budgets/history/")
        self.assertEqual(res.status_code, 200)
        self.assertEqual(res.json()["month"], date.today().strftime("%Y-%m"))

    def test_history_rejects_bad_month(self):
        for bad in ("2026-13", "October", "2026", "abcd-01"):
            res = self.client.get("/api/budgets/history/", {"month": bad})
            self.assertEqual(res.status_code, 400, bad)
            self.assertIn("error", res.json())
