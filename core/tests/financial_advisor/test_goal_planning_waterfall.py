from datetime import date, timedelta
from decimal import Decimal
from unittest import mock

from django.contrib.auth import get_user_model
from django.test import TestCase

from core.models import Currency, Goal
from core.services.financial_advisor import GoalPlanningService

TODAY = date(2026, 12, 9)


class GoalWaterfallTests(TestCase):
    def setUp(self):
        self.user = get_user_model().objects.create_user("goal_wf", password="x")
        self.egp = Currency.objects.get_or_create(code="EGP", defaults={"symbol": "E", "name": "Pound"})[0]

    def _goal(self, name, target, saved, months, priority="High", currency=None):
        goal = Goal.objects.create(
            owner=self.user, name=name, goal_type="Savings", target_amount=Decimal(target),
            current_saved_amount=Decimal(saved), currency=currency or self.egp,
            target_date=TODAY + timedelta(days=30 * months + 1), priority=priority,
        )
        Goal.objects.filter(pk=goal.pk).update(created_at=goal.created_at.replace(year=2026, month=12, day=9))
        return goal

    def _payload(self, capacity):
        service = GoalPlanningService(self.user, today=TODAY, monthly_capacity_override=capacity)
        with mock.patch.object(service, "_rates", return_value={"EGP": 1.0}):
            return service.payload()

    def test_capacity_is_income_minus_shared_baseline_minus_installment(self):
        service = GoalPlanningService(self.user, today=TODAY)
        fake = {"total_monthly_income": 1000.0, "avg_monthly_expenses": 300.0}
        with mock.patch.object(service._net_worth_service, "certificate_forecast_payload", return_value=fake):
            self.assertEqual(service._monthly_capacity_base(), 700.0)
        self.assertEqual(service._capacity_parts["monthly_expenses_base"], 300.0)

    def test_waterfall_statuses_add_up_with_summary(self):
        self._goal("First", 12000, 0, 12, "High")      # needs 1000/month
        self._goal("Second", 12000, 0, 12, "Medium")   # needs 1000/month
        self._goal("Third", 6000, 0, 12, "Low")
        payload = self._payload(1500.0)
        by_name = {g["name"]: g for g in payload["goals"]}
        self.assertEqual(by_name["First"]["funding_state"], "full")
        self.assertEqual(by_name["Second"]["funding_state"], "partial")
        self.assertEqual(by_name["Third"]["funding_state"], "none")
        self.assertEqual(by_name["Third"]["status"], "at_risk")
        total_funded = sum(g["funded_monthly_base"] for g in payload["goals"])
        self.assertLessEqual(total_funded, 1500.0)
        s = payload["summary"]
        self.assertEqual(
            s["on_track_goals"] + s["needs_attention_goals"] + s["at_risk_goals"] + s["achieved_goals"] + s["unknown_goals"],
            s["total_goals"],
        )
        self.assertEqual(s["at_risk_goals"], len([g for g in payload["goals"] if g["status"] in ("at_risk", "critical")]))

    def test_saved_is_clamped_and_goal_is_achieved(self):
        self._goal("Done", 1000, 5000, 6)
        payload = self._payload(100.0)
        goal = payload["goals"][0]
        self.assertEqual(goal["current_saved_base"], 1000.0)
        self.assertEqual(goal["status"], "achieved")
        self.assertEqual(payload["summary"]["overall_progress_pct"], 100.0)

    def test_missing_exchange_rate_is_unknown_with_warning(self):
        foreign = Currency.objects.get_or_create(code="ZZZ", defaults={"symbol": "Z", "name": "Nowhere"})[0]
        self._goal("Abroad", 1000, 1000, 6, currency=foreign)
        payload = self._payload(100.0)
        self.assertEqual(payload["goals"][0]["status"], "unknown")
        self.assertEqual(payload["warnings"][0]["key"], "goal_planning_warning_missing_rate")
        self.assertEqual(payload["summary"]["unknown_goals"], 1)
        self.assertEqual(payload["summary"]["achieved_goals"], 0)

    def test_overview_reads_backend_goal_counts(self):
        from core.services.financial_advisor.overview_service.context import OverviewContext
        from core.services.financial_advisor.overview_service.metrics_extraction import extract_goal_metrics

        ctx = OverviewContext.__new__(OverviewContext)
        ctx.goal_payload = {"summary": {
            "total_goals": 6, "achieved_goals": 1, "on_track_goals": 2,
            "needs_attention_goals": 2, "at_risk_goals": 1, "overall_progress_pct": 40,
        }}
        extract_goal_metrics(ctx)
        self.assertEqual((ctx.goals_total, ctx.goals_completed, ctx.goals_on_track), (6, 1, 2))
        self.assertEqual((ctx.goals_needs_attention, ctx.goals_delayed), (2, 1))
