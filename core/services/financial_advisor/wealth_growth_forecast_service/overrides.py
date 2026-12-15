from __future__ import annotations

from typing import TYPE_CHECKING, Any, Callable, Dict, List

from .cash_deltas import cumulative_cash_deltas
from .utils import _to_float

_EXPENSE_EVENT_TYPES = ("expenses", "mortgage_payment")


class OverridesMixin:
    # Contract provided by the composed WealthGrowthForecastService (service.py) and
    # its sibling mixins; declared for type checkers only (no runtime effect).
    if TYPE_CHECKING:
        MONTHS_AHEAD: int
        _build_series: Callable[[Dict[str, Any], str], Dict[str, Any]]
        _portfolio: Callable[[], Dict[str, Any]]
    """Applies caller-supplied overrides on the shared month grid, then builds the series.

    Supported override keys
    -----------------------
    monthly_salary_scale / monthly_salary_delta : multiplier / additive change of monthly salary.
    monthly_expense_scale / monthly_expense_delta : multiplier / additive change of monthly spending + mortgage.
    recurring_effects : [{"start_month", "end_month" | None, "monthly_delta"}] dated monthly cash effects
        (positive = more cash). Month 1 is the first future month.
    lump_sum_outflows / lump_sum_inflows : [{"month_index", "amount"}]; month m is visible from month m on.
    gold_value : target gold value. Zero-sum: the difference is paid from / added to cash, with a shortfall warning.
    asset_additions : [{"month_index", "value"}] assets that appear (house, car, business capital).
    liabilities : [{"origin_month", "start_month", "principal", "monthly_payment", "annual_rate_pct"}] loans that amortize.
    certificate_reinvest : "reinvest" (matured principal is rolled over and keeps earning) or
        "cashout" (matured principal and interest stay as cash, no reinvestment).
    """

    def _expense_run_rate(self, portfolio: Dict[str, Any]) -> float:
        """Monthly spending incl. mortgage from the typed events of the next three full forecast months."""
        timeline = portfolio.get("cash_timeline", [])[1:4] or portfolio.get("cash_timeline", [])[:3]
        if not timeline:
            return _to_float(portfolio.get("monthly_expenses", 0.0))
        total = sum(
            abs(_to_float(ev.get("amount")))
            for month in timeline
            for ev in month.get("events", [])
            if str(ev.get("type", "")) in _EXPENSE_EVENT_TYPES
        )
        return total / len(timeline)

    def _scale_delta_effects(self, portfolio: Dict[str, Any], overrides: dict) -> List[dict]:
        salary_delta = portfolio.get("monthly_salary", 0.0) * (float(overrides.get("monthly_salary_scale", 1.0)) - 1.0)
        salary_delta += float(overrides.get("monthly_salary_delta", 0.0))
        expense_delta = self._expense_run_rate(portfolio) * (float(overrides.get("monthly_expense_scale", 1.0)) - 1.0)
        expense_delta += float(overrides.get("monthly_expense_delta", 0.0))
        net = salary_delta - expense_delta
        return [{"start_month": 1, "end_month": None, "monthly_delta": net}] if net else []

    def forecast_with_overrides(self, scenario: str, overrides: dict | None = None) -> dict:
        portfolio = dict(self._portfolio())
        overrides = overrides or {}
        warnings: List[dict] = []
        lumps = [
            {"month_index": it.get("month_index", 0), "amount": -float(it.get("amount", 0.0))}
            for it in overrides.get("lump_sum_outflows", [])
        ] + [
            {"month_index": it.get("month_index", 0), "amount": float(it.get("amount", 0.0))}
            for it in overrides.get("lump_sum_inflows", [])
        ]

        if "gold_value" in overrides:
            target = max(0.0, float(overrides["gold_value"]))
            diff = target - portfolio["gold_value"]
            available = portfolio["current_cash"] + portfolio["bank_balances"]
            if diff > available:
                warnings.append({"key": "wealth_growth_warning_gold_shortfall", "shortfall": round(diff - available, 2)})
            portfolio["gold_value"] = target
            lumps.append({"month_index": 0, "amount": -diff})  # zero-sum: cash pays for gold, gold sale adds cash

        recurring = self._scale_delta_effects(portfolio, overrides) + list(overrides.get("recurring_effects", []))
        portfolio["cash_adjustments"] = cumulative_cash_deltas(self.MONTHS_AHEAD, recurring, lumps)
        portfolio["asset_additions"] = list(overrides.get("asset_additions", []))
        portfolio["liabilities"] = list(overrides.get("liabilities", []))
        if overrides.get("certificate_reinvest") in ("reinvest", "cashout"):
            portfolio["certificate_mode"] = overrides["certificate_reinvest"]
        portfolio["warnings"] = warnings
        return self._build_series(portfolio, scenario)
