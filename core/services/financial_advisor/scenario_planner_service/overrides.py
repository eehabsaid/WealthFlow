"""Scenario-event-to-forecast-override translation for ScenarioPlannerService.

Every effect is placed on the shared month grid (see wealth_growth_forecast_service/grid.py): recurring effects
start in the event's month, one-off amounts land in it, and houses/cars/businesses add an asset and (when
financed) a loan that amortizes, so net worth is right. Events with no effect, past dates and dates beyond
the 12-month horizon produce notices instead of being silently clamped.
"""
from __future__ import annotations

from datetime import date
from typing import TYPE_CHECKING, Any, Dict, List

from core.models import ScenarioEvent

from .config import _to_float

if TYPE_CHECKING:
    from django.contrib.auth.models import User

HORIZON_MONTHS = 12


class OverridesMixin:
    # Contract provided by the composed ScenarioPlannerService (__init__.py);
    # declared for type checkers only (no runtime effect).
    if TYPE_CHECKING:
        today: date
        user: User
    def _events_to_overrides(
        self, events: List[ScenarioEvent], monthly_salary: float = 0.0
    ) -> tuple[dict, float, int | None]:
        """Returns (overrides for WealthGrowthForecastService, total added debt, retirement target age)."""
        recurring: List[dict] = []
        outflows: List[dict] = []
        inflows: List[dict] = []
        assets: List[dict] = []
        loans: List[dict] = []
        notices: List[dict] = []
        added_debt = 0.0
        target_age: int | None = None

        for ev in events:
            etype = str(ev.event_type or "").lower()
            p = ev.params or {}
            ev_date = ev.event_date or self.today
            idx = (ev_date.year - self.today.year) * 12 + ev_date.month - self.today.month
            note = lambda key, **extra: notices.append({"event_id": ev.id, "event_type": etype, "key": key, **extra})
            if idx > HORIZON_MONTHS:
                note("scenario_planner_warning_beyond_horizon", months=idx)
                continue
            if ev_date < self.today:
                note("scenario_planner_warning_past_dated")
                idx = 0
            start = max(1, idx)

            def cost(amount: float) -> None:
                if amount > 0:
                    outflows.append({"month_index": idx, "amount": amount})

            def monthly(amount: float, kind: str, begin: int = start, end: int | None = None) -> None:
                if amount:
                    recurring.append({"start_month": begin, "end_month": end, "monthly_delta": amount, "kind": kind})

            def finance(price: float, down: float, payment: float, rate: float) -> None:
                nonlocal added_debt
                if price > 0:
                    assets.append({"month_index": idx, "value": price})
                if price > down:
                    loans.append({"origin_month": idx, "start_month": start, "principal": price - down, "monthly_payment": payment,
                                  "annual_rate_pct": rate})
                    added_debt += price - down
                monthly(-payment, "expense")

            if etype in ("house", "car"):
                price, down = _to_float(p.get("purchase_price")), _to_float(p.get("down_payment"))
                cost(down)
                finance(price, down, _to_float(p.get("monthly_installment")), _to_float(p.get("mortgage_rate_pct")))
                monthly(-_to_float(p.get("maintenance_monthly")), "expense")
                if price <= 0 and down <= 0:
                    note("scenario_planner_notice_no_effect_zero_amounts")
            elif etype == "salary_change":
                if p.get("change_type", "percentage") == "percentage":
                    amount = monthly_salary * _to_float(p.get("salary_change_pct")) / 100.0
                    if monthly_salary <= 0:
                        note("scenario_planner_notice_no_effect_no_salary")
                else:
                    amount = _to_float(p.get("salary_change_amount"))
                monthly(amount, "salary")
            elif etype in ("marriage", "child"):
                cost(_to_float(p.get("one_time_cost")))
                monthly(-_to_float(p.get("new_monthly_expense")), "expense")
            elif etype == "inheritance":
                if _to_float(p.get("lump_sum_amount")) > 0:
                    inflows.append({"month_index": idx, "amount": _to_float(p.get("lump_sum_amount"))})
            elif etype == "medical":
                cost(_to_float(p.get("one_time_cost")))
                monthly(-_to_float(p.get("monthly_ongoing_cost") or p.get("ongoing_cost")), "expense")
            elif etype == "business":
                capital = _to_float(p.get("capital_investment"))
                cost(capital)
                if capital > 0:
                    assets.append({"month_index": idx, "value": capital})
                monthly(_to_float(p.get("monthly_net_profit")), "income")
            elif etype == "job_loss":
                months = max(1, int(_to_float(p.get("duration_months") or HORIZON_MONTHS)))
                if monthly_salary <= 0:
                    note("scenario_planner_notice_no_effect_no_salary")
                monthly(-monthly_salary, "salary", end=start + months - 1)
            elif etype == "retirement":
                age = _to_float(p.get("target_age"))
                target_age = int(age) if age > 0 else target_age

        overrides: Dict[str, Any] = {"notices": notices}
        for key, value in (("recurring_effects", recurring), ("lump_sum_outflows", outflows), ("lump_sum_inflows", inflows),
                           ("asset_additions", assets), ("liabilities", loans)):
            if value:
                overrides[key] = value
        return overrides, added_debt, target_age
