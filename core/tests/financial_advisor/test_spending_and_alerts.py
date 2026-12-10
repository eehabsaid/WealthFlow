from datetime import date
from types import SimpleNamespace

from django.contrib.auth import get_user_model
from django.test import TestCase

from core.models import Expense
from core.services.financial_advisor.overview_service.alerts import build_alerts
from core.services.financial_advisor.overview_service.context import OverviewContext
from core.services.financial_advisor.overview_service.metrics_extraction import extract_spending_trend
from core.services.financial_advisor.spending_intelligence_service.service import SpendingIntelligenceService

TODAY = date(2026, 12, 11)


class SpendingTests(TestCase):
    def setUp(self):
        self.user = get_user_model().objects.create_user("spend_u", password="x")

    def _add(self, when, amount, source=""):
        Expense.objects.create(owner=self.user, date=when, year=when.year, month=when.month, amount=amount,
                               amount_base=amount, source_type=source, source_id=Expense.objects.count() + 1 if source else None)

    def test_one_off_asset_entries_are_not_spending_habits(self):
        self._add(date(2026, 11, 3), 1000)
        self._add(date(2026, 11, 4), 90000, "asset_renovation")
        payload = SpendingIntelligenceService(self.user, today=TODAY).payload()
        self.assertEqual(payload["categories"][0]["amount_base"], 1000.0)
        self.assertEqual(payload["key_findings"]["largest_expense"]["amount_base"], 1000.0)
        self.assertEqual(payload["asset_system_entries"]["total_base"], 90000.0)
        self.assertEqual(payload["asset_system_entries"]["by_type"][0]["source_type"], "asset_renovation")

    def test_insights_compare_the_last_two_full_months_not_the_running_month(self):
        self._add(date(2026, 10, 5), 1000)
        self._add(date(2026, 11, 5), 2000)
        self._add(date(2026, 12, 2), 10)  # the running month is tiny so far: must not read as a 99% drop
        keys = [i["key"] for i in SpendingIntelligenceService(self.user, today=TODAY).payload()["ai_insights"]]
        self.assertIn("spending_intelligence_insight_increased", keys)
        self.assertNotIn("spending_intelligence_insight_decreased", keys)

    def test_overview_spending_alert_is_month_to_date_against_the_baseline(self):
        for month_start in (date(2026, 9, 1), date(2026, 10, 1), date(2026, 11, 1)):
            self._add(month_start, 3100)
        self._add(date(2026, 12, 3), 2000)  # baseline 3100 * 11/31 = 1100 expected so far
        service = SimpleNamespace(owner=self.user, today=TODAY)
        ctx = OverviewContext(service=service)
        ctx.avg_monthly_expenses = 3100.0
        extract_spending_trend(ctx)
        self.assertEqual(ctx.this_month_spending, 2000.0)
        self.assertAlmostEqual(ctx.spending_increase, (2000 - 1100) / 1100 * 100, places=1)
        ctx.has_expense_baseline, ctx.emergency_months = True, 8.0
        ctx.nearest_maturity, ctx.cash_flow_payload = {}, {"timeline": []}
        build_alerts(ctx)
        spending = [a for a in ctx.alerts_sorted if a["title_key"] == "overview_alert_spending_increased_title"]
        self.assertEqual(spending[0]["severity"], "warning")
        self.assertNotIn("title_fallback", spending[0])

    def test_mortgage_alert_only_when_an_installment_is_really_due_soon(self):
        service = SimpleNamespace(owner=self.user, today=TODAY)
        for due, expected in (("2026-12-15", True), ("2027-01-31", False)):
            ctx = OverviewContext(service=service)
            ctx.has_expense_baseline, ctx.emergency_months, ctx.nearest_maturity = True, 8.0, {}
            ctx.cash_flow_payload = {"timeline": [{"events": [{"type": "mortgage_payment", "date": due, "amount": -500}]}]}
            build_alerts(ctx)
            found = any(a["title_key"] == "overview_alert_mortgage_due_title" for a in ctx.alerts_sorted)
            self.assertEqual(found, expected, due)
