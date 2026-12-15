from __future__ import annotations

from datetime import date
from typing import TYPE_CHECKING, Any, Callable, Dict

from core.services.financial_advisor import advisor_config

from .grid import cash_at_month, month_end_for_index


class SeriesBuilderMixin:
    """Builds the month-by-month forecast series for a given scenario on the 0..N month grid."""

    # Contract provided by the composed WealthGrowthForecastService (service.py) and
    # its sibling mixins; declared for type checkers only (no runtime effect).
    if TYPE_CHECKING:
        today: date
        MONTHS_AHEAD: int
        _certificate_mode: Callable[[Dict[str, Any]], str]
        _certificate_state: Callable[[Dict[str, Any], date, str, float], tuple[float, float]]
        _gold_monthly_growth_rate: Callable[[Dict[str, Any]], float]
        _project_gold: Callable[[float, int, float], float]
        _scenario_gold_rate: Callable[[float, str, Dict[str, Any]], float]

    def _fixed_assets_at(self, portfolio: Dict[str, Any], month_end, month_index: int, annual_pct: float) -> float:
        sold = sum(s["value"] for s in portfolio["asset_sales"] if s["date"] <= month_end)
        owned = max(0.0, portfolio["fixed_assets"] - sold)
        return owned * ((1.0 + annual_pct / 100.0) ** (month_index / 12.0))

    @staticmethod
    def _loan_balance(loan: Dict[str, Any], month_index: int) -> float:
        """Remaining loan after the payments made so far (standard amortization; rate 0 = straight-line)."""
        if month_index < loan.get("origin_month", loan["start_month"]):
            return 0.0  # the loan does not exist yet
        paid = max(0, month_index - loan["start_month"] + 1)
        rate = loan.get("annual_rate_pct", 0.0) / 1200.0
        growth = (1.0 + rate) ** paid
        if rate == 0:
            remaining = loan["principal"] - loan["monthly_payment"] * paid
        else:
            remaining = loan["principal"] * growth - loan["monthly_payment"] * (growth - 1.0) / rate
        return max(0.0, remaining)

    def _expense_inflation_cost(self, portfolio: Dict[str, Any], month_index: int, annual_pct: float) -> float:
        """Extra spending versus today's level, accumulated over the months so far."""
        base = portfolio["monthly_expenses"]
        return sum(base * (((1.0 + annual_pct / 100.0) ** (step / 12.0)) - 1.0) for step in range(1, month_index + 1))

    def _component_forecast(self, portfolio: Dict[str, Any], month_index: int, scenario: str, gold_rate: float) -> Dict[str, Any]:
        a = advisor_config.get_dict("WEALTH_SCENARIO_ASSUMPTIONS")[scenario]
        month_end = month_end_for_index(self.today, month_index)
        cash = cash_at_month(portfolio["cash_timeline"], self.today, month_index, portfolio["current_cash"])
        cash += portfolio.get("cash_adjustments", [0.0] * (self.MONTHS_AHEAD + 1))[month_index]
        cash -= self._expense_inflation_cost(portfolio, month_index, a["expense_growth_annual_pct"])
        certificates, cert_cash = self._certificate_state(
            portfolio, month_end, self._certificate_mode(portfolio), a["certificate_rate_factor"]
        )
        liquid_cash = cash + cert_cash + portfolio["bank_balances"]
        fixed_assets = self._fixed_assets_at(portfolio, month_end, month_index, a["fixed_asset_annual_pct"])
        gold_value = self._project_gold(portfolio["gold_value"], month_index, gold_rate)
        added_assets = sum(a["value"] for a in portfolio.get("asset_additions", []) if a["month_index"] <= month_index)
        liabilities = sum(self._loan_balance(loan, month_index) for loan in portfolio.get("liabilities", []))
        net_worth = liquid_cash + fixed_assets + added_assets + gold_value + certificates - liabilities
        return {
            "month_index": month_index,
            "month_end": month_end.isoformat(),
            "liquid_cash": round(liquid_cash, 2),
            "fixed_assets": round(fixed_assets + added_assets, 2),
            "liabilities": round(liabilities, 2),
            "gold": round(gold_value, 2),
            "certificates": round(certificates, 2),
            "net_worth": round(net_worth, 2),
        }

    def _build_series(self, portfolio: Dict[str, Any], scenario: str) -> Dict[str, Any]:
        gold_base_rate = self._gold_monthly_growth_rate(portfolio)
        gold_rate = self._scenario_gold_rate(gold_base_rate, scenario, portfolio)
        points = [self._component_forecast(portfolio, m, scenario, gold_rate) for m in range(0, self.MONTHS_AHEAD + 1)]
        return {
            "scenario": scenario,
            "gold_monthly_rate": round(gold_rate * 100.0, 4),
            "points": points,
            "warnings": list(portfolio.get("warnings", [])),
            "final_net_worth": points[-1]["net_worth"],
            "net_worth_increase": round(points[-1]["net_worth"] - portfolio["current_net_worth"], 2),
        }
