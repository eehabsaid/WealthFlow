from __future__ import annotations

from datetime import date

from core.services.financial_advisor.cash_flow_forecast_service import CashFlowForecastService
from core.services.balance.net_worth_service import NetWorthService
from core.services.financial_advisor.data_presence import has_risk_data

from core.services.financial_advisor import advisor_config

from .breakdown_summary import BreakdownSummaryMixin
from .certificates import CertificateForecastMixin
from .gold_growth import GoldGrowthMixin
from .overrides import OverridesMixin
from .portfolio_data import PortfolioDataMixin
from .series_builder import SeriesBuilderMixin


class WealthGrowthForecastService(
    PortfolioDataMixin,
    CertificateForecastMixin,
    GoldGrowthMixin,
    SeriesBuilderMixin,
    BreakdownSummaryMixin,
    OverridesMixin,
):
    MONTHS_AHEAD = 12

    def __init__(self, owner, today: date | None = None, net_worth_service: NetWorthService | None = None):
        self.owner = owner
        self.today = today or date.today()
        self._net_worth_service = net_worth_service or NetWorthService(owner)
        self._cash_flow_service = CashFlowForecastService(owner, today=self.today, net_worth_service=self._net_worth_service)

    def payload(self) -> dict:
        portfolio = self._portfolio()
        current_net_worth = portfolio["current_net_worth"]

        series = {
            scenario: self._build_series(portfolio, scenario)
            for scenario in ("conservative", "expected", "optimistic")
        }

        expected_points = series["expected"]["points"]
        breakdown = self._breakdown(portfolio, expected_points)
        summary = self._summary(portfolio, breakdown, expected_points)

        month_labels = ["Current"] + [point["month_end"] for point in expected_points[1:]]

        return {
            "as_of": self.today.isoformat(),
            "is_empty": not has_risk_data(self.owner),
            "current_net_worth": round(current_net_worth, 2),
            "month_labels": month_labels,
            "series": series,
            "assumptions": self._assumptions(portfolio, series),
            "checkpoints": {
                "current": round(current_net_worth, 2),
                "next_month": round(expected_points[1]["net_worth"], 2),
                "month_3": round(expected_points[3]["net_worth"], 2),
                "month_6": round(expected_points[6]["net_worth"], 2),
                "month_12": round(expected_points[12]["net_worth"], 2),
            },
            "breakdown": breakdown,
            "summary": summary,
            "scenario_cards": {
                "conservative": {
                    "current": round(current_net_worth, 2),
                    "forecast": round(series["conservative"]["final_net_worth"], 2),
                    "difference": round(series["conservative"]["net_worth_increase"], 2),
                    "growth_pct": round((series["conservative"]["net_worth_increase"] / current_net_worth * 100.0) if current_net_worth > 0 else 0.0, 2),
                },
                "expected": {
                    "current": round(current_net_worth, 2),
                    "forecast": round(series["expected"]["final_net_worth"], 2),
                    "difference": round(series["expected"]["net_worth_increase"], 2),
                    "growth_pct": round((series["expected"]["net_worth_increase"] / current_net_worth * 100.0) if current_net_worth > 0 else 0.0, 2),
                },
                "optimistic": {
                    "current": round(current_net_worth, 2),
                    "forecast": round(series["optimistic"]["final_net_worth"], 2),
                    "difference": round(series["optimistic"]["net_worth_increase"], 2),
                    "growth_pct": round((series["optimistic"]["net_worth_increase"] / current_net_worth * 100.0) if current_net_worth > 0 else 0.0, 2),
                },
            },
            "scenario_labels": {
                "conservative": "conservative",
                "expected": "expected",
                "optimistic": "optimistic",
            },
        }

    def _assumptions(self, portfolio: dict, series: dict) -> dict:
        """The numbers behind each scenario, shown in the Assumptions panel (values come from advisor_config)."""
        configured = advisor_config.get_dict("WEALTH_SCENARIO_ASSUMPTIONS")
        return {
            name: {
                "gold_monthly_pct": series[name]["gold_monthly_rate"],
                "gold_damping": advisor_config.get_float("WEALTH_GOLD_DAMPING"),
                "fixed_asset_annual_pct": configured[name]["fixed_asset_annual_pct"],
                "expense_growth_annual_pct": configured[name]["expense_growth_annual_pct"],
                "certificate_rate_factor": configured[name]["certificate_rate_factor"],
                "certificate_mode": self._certificate_mode(portfolio),
            }
            for name in series
        }
