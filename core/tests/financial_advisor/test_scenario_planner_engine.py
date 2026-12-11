from datetime import date
from types import SimpleNamespace
from unittest import mock

from django.contrib.auth import get_user_model
from django.test import TestCase

from core.models import UserProfile
from core.services.financial_advisor import WealthGrowthForecastService
from core.services.financial_advisor.scenario_planner_service import ScenarioPlannerService
from core.tests.financial_advisor.test_wealth_growth_engine import TODAY, _portfolio


def _event(etype, when, **params):
    return SimpleNamespace(id=1, event_type=etype, event_date=when, params=params)


class ScenarioPlannerEngineTests(TestCase):
    def setUp(self):
        self.user = get_user_model().objects.create_user("sp_engine", password="x")
        self.service = ScenarioPlannerService(self.user, today=TODAY)

    def _ov(self, *events, salary=0.0):
        return self.service._events_to_overrides(list(events), monthly_salary=salary)

    def test_house_adds_asset_and_loan_and_recurring_cost_from_the_event_month(self):
        ov, debt, _ = self._ov(_event("house", date(2027, 3, 10), purchase_price=1200000, down_payment=200000,
                                      monthly_installment=10000, mortgage_rate_pct=0))
        self.assertEqual(ov["lump_sum_outflows"], [{"month_index": 3, "amount": 200000.0}])
        self.assertEqual(ov["asset_additions"], [{"month_index": 3, "value": 1200000.0}])
        self.assertEqual(ov["liabilities"][0]["principal"], 1000000.0)
        self.assertEqual(debt, 1000000.0)
        effect = ov["recurring_effects"][0]
        self.assertEqual((effect["start_month"], effect["monthly_delta"]), (3, -10000.0))

    def test_house_purchase_keeps_net_worth_correct_in_the_forecast(self):
        ov, _, _ = self._ov(_event("house", date(2027, 3, 10), purchase_price=1200000, down_payment=200000,
                                   monthly_installment=10000, mortgage_rate_pct=0))
        service = WealthGrowthForecastService(self.user, today=TODAY)
        with mock.patch.object(service, "_portfolio", return_value=_portfolio(current_cash=2000000.0, current_net_worth=2000000.0,
                                                                              cash_timeline=[dict(m, ending_cash=2000000.0) for m in _portfolio()["cash_timeline"]])):
            base = service.forecast_with_overrides("expected", {})["points"]
            moved = service.forecast_with_overrides("expected", ov)["points"]
        for month in (2, 3, 6, 12):
            self.assertEqual(moved[month]["net_worth"], base[month]["net_worth"], month)  # buying is net-worth neutral
        self.assertEqual(moved[12]["liabilities"], 1000000.0 - 10 * 10000)
        self.assertEqual(moved[2]["liabilities"], 0)

    def test_job_loss_removes_salary_from_the_event_month_for_the_duration(self):
        ov, _, _ = self._ov(_event("job_loss", date(2027, 2, 5), duration_months=4), salary=1000.0)
        effect = ov["recurring_effects"][0]
        self.assertEqual((effect["start_month"], effect["end_month"], effect["monthly_delta"]), (2, 5, -1000.0))

    def test_event_with_no_effect_says_why(self):
        ov, _, _ = self._ov(_event("job_loss", date(2027, 2, 5), duration_months=4), salary=0.0)
        self.assertEqual(ov["notices"][0]["key"], "scenario_planner_notice_no_effect_no_salary")
        ov, _, _ = self._ov(_event("salary_change", date(2027, 2, 5), change_type="percentage", salary_change_pct=10), salary=0.0)
        self.assertEqual(ov["notices"][0]["key"], "scenario_planner_notice_no_effect_no_salary")

    def test_events_beyond_the_horizon_are_flagged_not_clamped_and_past_dates_warn(self):
        ov, _, _ = self._ov(_event("marriage", date(2028, 9, 1), one_time_cost=500000, new_monthly_expense=5000))
        self.assertEqual(ov["notices"][0]["key"], "scenario_planner_warning_beyond_horizon")
        self.assertNotIn("lump_sum_outflows", ov)
        ov, _, _ = self._ov(_event("medical", date(2026, 10, 1), one_time_cost=1000))
        self.assertEqual(ov["notices"][0]["key"], "scenario_planner_warning_past_dated")
        self.assertEqual(ov["lump_sum_outflows"][0]["month_index"], 0)

    def test_loan_amortization(self):
        loan = {"start_month": 1, "principal": 12000.0, "monthly_payment": 1000.0, "annual_rate_pct": 0.0}
        self.assertEqual(WealthGrowthForecastService._loan_balance(loan, 6), 6000.0)
        loan.update(annual_rate_pct=12.0, principal=11255.08)  # 12 payments of 1,000 at 1% a month clear it
        self.assertAlmostEqual(WealthGrowthForecastService._loan_balance(loan, 12), 0.0, delta=0.5)

    def test_retirement_uses_investable_assets_and_the_withdrawal_rate(self):
        UserProfile.objects.update_or_create(user=self.user, defaults={"birthday": date(1976, 12, 10)})
        service = ScenarioPlannerService(get_user_model().objects.get(pk=self.user.pk), today=TODAY)
        result = service._compute_retirement_readiness(150000.0, 1000.0, 60)
        self.assertEqual(result["required_nest_egg_base"], 300000.0)  # 12,000 a year / 4%
        self.assertEqual(result["readiness_pct"], 50.0)
        self.assertEqual(result["years_to_retirement"], 11)  # turns 50 tomorrow
        self.assertEqual(result["assumption"]["multiplier"], 25.0)

    def test_insights_carry_translation_keys_not_english_sentences(self):
        baseline = {"cash_coverage_months": 8.0, "goal_achievement_pct": 60.0, "total_debt": 0.0, "net_worth_12m": 1000.0}
        scenario = {"cash_coverage_months": 2.0, "goal_achievement_pct": 40.0, "total_debt": 500000.0,
                    "net_worth_12m": 900.0, "gold_allocation_pct": 5.0}
        insights = self.service.generate_insights(baseline, scenario)
        self.assertGreaterEqual(len(insights), 3)
        for item in insights:
            self.assertNotIn("impact_text", item)
            self.assertNotIn("action_text", item)
            for key in ("impact_key", "action_key", "alternative_key"):
                self.assertTrue(item[key].startswith("scenario_planner_insight_"), item)
        low = next(i for i in insights if i["title_key"].endswith("emer_fund_low_title"))
        self.assertEqual(low["params"]["months"], "2.0")
