"""Per-goal calculation phase: rates, status classification, GoalCalc construction."""

from __future__ import annotations

from datetime import date
from typing import TYPE_CHECKING, Dict

from core.models import Goal

from .context import GoalCalc, _to_float

if TYPE_CHECKING:
    from django.contrib.auth.models import User

    from core.services.balance.net_worth_service import NetWorthService


class GoalCalculationMixin:
    """Rate lookups, status classification, and single-goal calculation."""

    # Contract provided by the composed GoalPlanningService (__init__.py);
    # declared for type checkers only (no runtime effect).
    if TYPE_CHECKING:
        owner: User
        today: date
        _net_worth_service: NetWorthService
        _capacity_override: float | None

    def _rates(self) -> Dict[str, float]:
        comp = self._net_worth_service.advisor_components()
        rates = comp.get("rates", {})
        return {str(code or "").upper(): _to_float(value) for code, value in rates.items()}

    def _base_rate(self, currency_code: str, rates: Dict[str, float]) -> float:
        from core.services.shared.base_currency import get_user_base_code

        code = str(currency_code or "").upper() or get_user_base_code(self.owner)
        return _to_float(rates.get(code)) or 0.0

    def _months_left(self, target: date | None) -> int:
        if not target:
            return 0
        months = (target.year - self.today.year) * 12 + (target.month - self.today.month)
        if target.day > self.today.day:
            months += 1
        return max(0, months)

    def _priority_weight(self, priority: str) -> int:
        if priority == "High":
            return 3
        if priority == "Medium":
            return 2
        return 1

    def _goal_calc(self, goal: Goal, rates: Dict[str, float], monthly_capacity_base: float) -> GoalCalc:
        from core.services.shared.base_currency import get_user_base_code

        currency_code = getattr(goal.currency, "code", "") or get_user_base_code(self.owner)
        rate = self._base_rate(currency_code, rates)

        target_amount_base = _to_float(goal.target_amount) * rate
        current_saved_base = min(_to_float(goal.current_saved_amount) * rate, target_amount_base)
        remaining = max(0.0, target_amount_base - current_saved_base)
        progress_pct = 100.0 if target_amount_base <= 0 else min(100.0, (current_saved_base / target_amount_base) * 100.0)

        months_left = self._months_left(goal.target_date)
        monthly_required = 0.0
        if remaining > 0:
            monthly_required = remaining if months_left <= 0 else (remaining / months_left)

        elapsed_pct = self._elapsed_pct(goal)
        rate_missing = rate <= 0 and _to_float(goal.target_amount) > 0
        if rate_missing:
            status, status_key = "unknown", "goal_planning_status_unknown"
        elif remaining <= 0:
            status, status_key = "achieved", "goal_planning_status_achieved"
        elif months_left <= 0:
            status, status_key = "critical", "goal_planning_status_overdue"
        else:
            status, status_key = "on_track", "goal_planning_status_on_track"  # refined by the funding waterfall

        return GoalCalc(
            id=goal.id,
            name=goal.name,
            goal_type=goal.goal_type,
            priority=goal.priority,
            target_date=goal.target_date.isoformat() if goal.target_date else "",
            target_amount_base=round(target_amount_base, 2),
            current_saved_base=round(current_saved_base, 2),
            progress_pct=round(progress_pct, 2),
            remaining_amount_base=round(remaining, 2),
            months_left=months_left,
            monthly_required_base=round(monthly_required, 2),
            monthly_surplus_base=0.0,
            status=status,
            status_key=status_key,
            linked_asset_name=getattr(goal.linked_asset, "name", "") or "",
            elapsed_pct=elapsed_pct,
            rate_missing=rate_missing,
        )

    def _elapsed_pct(self, goal: Goal) -> float | None:
        if not goal.target_date or not goal.created_at:
            return None
        start = goal.created_at.date()
        total_days = (goal.target_date - start).days
        if total_days <= 0:
            return 100.0
        elapsed = (self.today - start).days
        return round(min(100.0, max(0.0, elapsed / total_days * 100.0)), 2)

    def _monthly_capacity_base(self) -> float:
        """Monthly income minus the shared expense baseline and the mortgage installment."""
        if self._capacity_override is not None:
            return self._capacity_override
        from core.services.financial_advisor.cash_flow_forecast_service import CashFlowForecastService

        payload = self._net_worth_service.certificate_forecast_payload(today=self.today)
        total_income = _to_float(payload.get("total_monthly_income"))
        monthly_expenses = _to_float(payload.get("avg_monthly_expenses"))
        installment = CashFlowForecastService(self.owner, self.today)._monthly_mortgage_installment_base()
        self._capacity_parts = {
            "monthly_income_base": round(total_income, 2),
            "monthly_expenses_base": round(monthly_expenses, 2),
            "monthly_mortgage_base": round(installment, 2),
        }
        return round(max(0.0, total_income - monthly_expenses - installment), 2)
