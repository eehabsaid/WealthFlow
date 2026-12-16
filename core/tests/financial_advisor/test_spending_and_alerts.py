from datetime import date
from types import SimpleNamespace

from django.contrib.auth import get_user_model
from django.test import TestCase

from core.models import Expense
from core.services.financial_advisor.overview_service.alerts import build_alerts
from core.services.financial_advisor.overview_service.context import OverviewContext
from core.services.financial_advisor.overview_service.metrics_extraction import extract_spending_trend
from core.services.financial_advisor.overview_service.spending_alert import evaluate_spending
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
        self._add(date(2026, 9, 5), 1000)
        self._add(date(2026, 10, 5), 1000)
        self._add(date(2026, 11, 5), 2000)
        self._add(date(2026, 12, 2), 10)  # the running month is tiny so far: must not read as a 99% drop
        payload = SpendingIntelligenceService(self.user, today=TODAY).payload()
        keys = [i["key"] for i in payload["ai_insights"]]
        self.assertIn("spending_intelligence_insight_increased", keys)
        self.assertNotIn("spending_intelligence_insight_decreased", keys)
        self.assertEqual(payload["insights_state"], "has_insights")
        self.assertFalse(payload["monthly_comparison"]["insufficient_history"])

    def test_insufficient_history_state_reports_how_many_months_are_needed(self):
        self._add(date(2026, 10, 5), 1000)
        self._add(date(2026, 11, 5), 2000)
        payload = SpendingIntelligenceService(self.user, today=TODAY).payload()
        self.assertEqual(payload["insights_state"], "insufficient_history")
        self.assertEqual(payload["ai_insights"], [])
        self.assertEqual(payload["insufficient_months_needed"], 3)
        self.assertTrue(payload["monthly_comparison"]["insufficient_history"])

    def test_flat_months_report_a_stable_state_not_an_empty_one(self):
        for month in (9, 10, 11):
            self._add(date(2026, month, 5), 1000)
        payload = SpendingIntelligenceService(self.user, today=TODAY).payload()
        keys = [i["key"] for i in payload["ai_insights"]]
        self.assertEqual(payload["insights_state"], "stable")
        self.assertIn("spending_intelligence_insight_mom_stable", keys)
        self.assertIn("spending_intelligence_insight_avg_tx", keys)

    def test_running_month_is_flagged_partial_in_the_monthly_comparison(self):
        self._add(date(2026, 10, 5), 1000)
        self._add(date(2026, 11, 5), 1000)
        self._add(date(2026, 12, 5), 1000)
        months = SpendingIntelligenceService(self.user, today=TODAY).payload()["monthly_comparison"]["months"]
        self.assertEqual([(m["year"], m["month"], m["partial"]) for m in months],
                         [(2026, 10, False), (2026, 11, False), (2026, 12, True)])

    def _spending_alerts(self, spent: float, baseline: float, today: date):
        service = SimpleNamespace(owner=self.user, today=today)
        ctx = OverviewContext(service=service)
        ctx.avg_monthly_expenses, ctx.this_month_spending = baseline, spent
        ctx.spending_alert = evaluate_spending(spent, baseline, today)
        ctx.has_expense_baseline, ctx.emergency_months = True, 8.0
        ctx.nearest_maturity, ctx.cash_flow_payload = {}, {"timeline": []}
        build_alerts(ctx)
        return ctx.spending_alert, [a for a in ctx.alerts_sorted if a["title_key"].startswith("overview_alert_spending_")]

    def test_month_to_date_spending_is_read_from_real_expenses(self):
        self._add(date(2026, 12, 3), 2000)
        service = SimpleNamespace(owner=self.user, today=TODAY)
        ctx = OverviewContext(service=service)
        ctx.avg_monthly_expenses = 3100.0
        extract_spending_trend(ctx)
        self.assertEqual(ctx.this_month_spending, 2000.0)
        self.assertEqual(ctx.spending_alert["mode"], "projected")  # day 11 pace: 2000/11*31 is far above 3100

    def test_early_month_lump_below_a_usual_month_does_not_warn_before_the_minimum_days(self):
        result, alerts = self._spending_alerts(2000.0, 3100.0, date(2026, 12, 5))
        self.assertIsNone(result["mode"])
        self.assertEqual(alerts, [])

    def test_genuinely_high_month_warns_against_a_full_usual_month(self):
        result, alerts = self._spending_alerts(3600.0, 3100.0, TODAY)
        self.assertEqual(result["mode"], "month_exceeded")
        self.assertEqual(alerts[0]["title_key"], "overview_alert_spending_month_exceeded_title")
        self.assertEqual(alerts[0]["severity"], "warning")
        danger, _ = self._spending_alerts(4200.0, 3100.0, TODAY)
        self.assertEqual(danger["level"], "danger")

    def test_run_rate_projection_warns_after_the_minimum_days(self):
        result, alerts = self._spending_alerts(2000.0, 3100.0, date(2026, 12, 15))
        self.assertEqual(result["mode"], "projected")
        self.assertEqual(alerts[0]["title_key"], "overview_alert_spending_projected_title")

    def test_normal_month_and_no_history_do_not_warn(self):
        self.assertIsNone(self._spending_alerts(1000.0, 3100.0, TODAY)[0]["mode"])
        self.assertIsNone(self._spending_alerts(500.0, 0.0, TODAY)[0]["mode"])

    def test_mortgage_alert_only_when_an_installment_is_really_due_soon(self):
        service = SimpleNamespace(owner=self.user, today=TODAY)
        for due, expected in (("2026-12-15", True), ("2027-01-31", False)):
            ctx = OverviewContext(service=service)
            ctx.has_expense_baseline, ctx.emergency_months, ctx.nearest_maturity = True, 8.0, {}
            ctx.cash_flow_payload = {"timeline": [{"events": [{"type": "mortgage_payment", "date": due, "amount": -500}]}]}
            build_alerts(ctx)
            found = any(a["title_key"] == "overview_alert_mortgage_due_title" for a in ctx.alerts_sorted)
            self.assertEqual(found, expected, due)
