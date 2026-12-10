from datetime import date
from unittest import mock

from django.contrib.auth import get_user_model
from django.test import TestCase

from core.services.financial_advisor import WealthGrowthForecastService
from core.services.financial_advisor.wealth_growth_forecast_service.cash_deltas import cumulative_cash_deltas
from core.services.financial_advisor.wealth_growth_forecast_service.grid import add_months

TODAY = date(2026, 12, 9)


def _timeline(inflows=None):
    inflows = inflows or {}
    cash, out = 1000.0, []
    for m in range(0, 13):
        key = add_months(date(2026, 12, 1), m).strftime("%Y-%m")
        cash += inflows.get(m, 0.0)
        out.append({"month": key, "ending_cash": cash, "events": []})
    return out


def _portfolio(**extra):
    base = {
        "current_net_worth": 1000.0, "current_cash": 1000.0, "bank_balances": 0.0, "fixed_assets": 0.0,
        "gold_value": 0.0, "certificate_value": 0.0, "certificate_interest_monthly": 0.0,
        "cash_checkpoints": {}, "cash_timeline": _timeline(), "gold_trend_30": 0.0, "gold_trend_90": 0.0,
        "gold_ma_gap_pct": 0.0, "gold_signal": 0.0, "monthly_rental_income": 0.0, "monthly_salary": 0.0,
        "monthly_certificate_income": 0.0, "total_monthly_income": 0.0, "monthly_expenses": 0.0,
        "certificate_rows": [], "asset_sales": [],
    }
    base.update(extra)
    return base


class WealthGrowthEngineTests(TestCase):
    def setUp(self):
        self.user = get_user_model().objects.create_user("wg_engine", password="x")

    def _run(self, portfolio, overrides=None):
        service = WealthGrowthForecastService(self.user, today=TODAY)
        with mock.patch.object(service, "_portfolio", return_value=portfolio):
            return service.forecast_with_overrides("expected", overrides)["points"]

    def test_monthly_delta_is_1000_at_month_1_and_12000_at_month_12(self):
        base = self._run(_portfolio())
        moved = self._run(_portfolio(), {"monthly_salary_delta": 1000})
        self.assertEqual(moved[0]["net_worth"], base[0]["net_worth"])
        self.assertEqual(moved[1]["net_worth"] - base[1]["net_worth"], 1000)
        self.assertEqual(moved[12]["net_worth"] - base[12]["net_worth"], 12000)

    def test_lump_sum_is_first_visible_in_its_own_month(self):
        base = self._run(_portfolio())
        moved = self._run(_portfolio(), {"lump_sum_outflows": [{"month_index": 5, "amount": 300}]})
        self.assertEqual(moved[4]["net_worth"], base[4]["net_worth"])
        self.assertEqual(moved[5]["net_worth"] - base[5]["net_worth"], -300)
        self.assertEqual(moved[12]["net_worth"] - base[12]["net_worth"], -300)

    def test_dated_recurring_effect_starts_in_its_month_and_stops(self):
        effect = {"start_month": 3, "end_month": 4, "monthly_delta": -100}
        self.assertEqual(cumulative_cash_deltas(6, [effect], [])[:7], [0, 0, 0, -100, -200, -200, -200])

    def test_gold_reallocation_is_zero_sum(self):
        base = self._run(_portfolio())
        moved = self._run(_portfolio(), {"gold_value": 400})
        self.assertEqual(moved[0]["gold"], 400)
        self.assertEqual(moved[0]["liquid_cash"], 600)
        self.assertEqual(moved[0]["net_worth"], base[0]["net_worth"])
        self.assertEqual(moved[12]["net_worth"], base[12]["net_worth"])

    def test_gold_purchase_beyond_cash_warns_about_the_shortfall(self):
        service = WealthGrowthForecastService(self.user, today=TODAY)
        with mock.patch.object(service, "_portfolio", return_value=_portfolio()):
            result = service.forecast_with_overrides("expected", {"gold_value": 1500})
        self.assertEqual(result["warnings"][0]["key"], "wealth_growth_warning_gold_shortfall")
        self.assertEqual(result["warnings"][0]["shortfall"], 500)

    def _cert_portfolio(self):
        row = {"principal": 1000.0, "expiry": date(2027, 3, 15), "annual_rate_pct": 12.0}
        return _portfolio(certificate_rows=[row], certificate_value=1000.0,
                          cash_timeline=_timeline({3: 1000.0}), current_net_worth=2000.0)

    def test_cashout_keeps_matured_principal_as_cash_and_reinvest_rolls_it_over(self):
        cash = self._run(self._cert_portfolio(), {"certificate_reinvest": "cashout"})
        roll = self._run(self._cert_portfolio(), {"certificate_reinvest": "reinvest"})
        self.assertEqual(cash[12]["certificates"], 0)
        self.assertEqual(roll[12]["certificates"], 1000)
        self.assertEqual(roll[12]["liquid_cash"], cash[12]["liquid_cash"] - 1000 + 90)  # 9 months x 1% x 1000
        self.assertGreater(roll[12]["net_worth"], cash[12]["net_worth"])

    def test_planned_asset_sale_removes_the_asset_on_the_sale_date(self):
        portfolio = _portfolio(fixed_assets=1000.0, current_net_worth=2000.0, cash_timeline=_timeline({3: 1000.0}),
                               asset_sales=[{"date": date(2027, 3, 10), "value": 1000.0}])
        points = self._run(portfolio, {"certificate_reinvest": "cashout"})
        self.assertEqual(points[2]["fixed_assets"] > 0, True)
        self.assertEqual(points[3]["fixed_assets"], 0)

    def test_gold_growth_is_capped_and_damped_not_extrapolated(self):
        portfolio = _portfolio(gold_value=1000.0, gold_trend_30=40.0, gold_trend_90=90.0, gold_ma_gap_pct=30.0)
        points = self._run(portfolio)
        max_monthly = 0.01
        self.assertLess(points[12]["gold"], 1000 * (1 + max_monthly) ** 12)
        self.assertGreater(points[12]["gold"], 1000)

    def test_series_start_equals_current_net_worth_on_real_shaped_data(self):
        points = self._run(_portfolio())
        self.assertEqual(points[0]["net_worth"], 1000)
