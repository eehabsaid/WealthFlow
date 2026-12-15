"""
NOTE: Part of the cash_flow_forecast_service package split (see helpers.py
docstring for the 200-line-per-file convention this package follows).

RecurringMixin: derives the recurring monthly cash-flow figures (expense
run-rate, salary, rental income, mortgage installments) and the salary
payment-day logic driven by ReminderRule config. Composed onto
CashFlowForecastService in core.py.
"""

from __future__ import annotations

import calendar
from datetime import date
from typing import TYPE_CHECKING, Dict

from core.models import AssetMortgage, ReminderRule
from core.services.balance.financial_sync_service import FinancialSyncService
from core.services.financial_advisor.shared import get_expense_baseline

from .helpers import to_float

if TYPE_CHECKING:
    from django.contrib.auth.models import User


class RecurringMixin:
    # Contract provided by the composed CashFlowForecastService (core.py);
    # declared for type checkers only (no runtime effect).
    if TYPE_CHECKING:
        owner: "User"
        today: date
        _salary_rule: "ReminderRule | None"
        _financial_sync_service: "FinancialSyncService"

    def _monthly_expense_base(self, rates: Dict[str, float]) -> float:
        return get_expense_baseline(self.owner, self.today).amount

    def _monthly_salary_base(self, year: int | None = None, month: str | None = None) -> float:
        from core.services.salary.salary_service import get_current_monthly_salary
        return get_current_monthly_salary(self.owner, year=year, month=month)

    def _get_salary_rule(self):
        if self._salary_rule is not None:
            return self._salary_rule

        # Prefer explicit salary-day reminder config used by the Reminder settings page.
        rule = ReminderRule.objects.filter(owner=self.owner, is_active=True, rule_type="salary_day").order_by("id").first()
        if rule is None:
            # Fallback to salary-unpaid trigger config if salary-day rule is not present.
            rule = ReminderRule.objects.filter(owner=self.owner, is_active=True, rule_type="salary_unpaid").order_by("id").first()

        self._salary_rule = rule
        return rule

    def _salary_payment_day(self, year: int, month: int) -> int:
        last_day = calendar.monthrange(year, month)[1]
        rule = self._get_salary_rule()
        if rule is None:
            # Keep historical default when no reminder rule is configured.
            return min(25, last_day)

        trigger = str(rule.salary_trigger or "").strip().lower()
        trigger_value = int(rule.salary_day or 1)

        if trigger == "day_of_month":
            return min(max(1, trigger_value), last_day)
        if trigger == "days_before_eom":
            return max(1, last_day - max(0, trigger_value))
        if trigger == "days_after_som":
            return min(max(1, trigger_value + 1), last_day)

        return min(max(1, trigger_value), last_day)

    def _monthly_rental_base(self) -> float:
        return to_float(self._financial_sync_service.period_rental_income_total("month", self.owner))

    def _active_mortgages(self):
        return list(
            AssetMortgage.objects.select_related("asset")
            .filter(asset__owner=self.owner, asset__status="Owned", remaining_balance__gt=0)
            .order_by("id")
        )

    def _monthly_mortgage_installment_base(self) -> float:
        """Installments still running today (assets are valued in the base currency)."""
        return sum(
            to_float(m.monthly_installment)
            for m in self._active_mortgages()
            if not m.end_date or m.end_date >= self.today
        )

    def _mortgage_payment_for_month(self, month_end, remaining: dict, fraction: float) -> float:
        """Installment due in a month: stops at the end date and never exceeds the remaining balance."""
        total = 0.0
        for mortgage in self._active_mortgages():
            end = mortgage.end_date
            if end and (month_end.year, month_end.month) > (end.year, end.month):
                continue
            left = remaining.setdefault(mortgage.id, to_float(mortgage.remaining_balance))
            payment = min(to_float(mortgage.monthly_installment) * fraction, left)
            remaining[mortgage.id] = left - payment
            total += max(0.0, payment)
        return total
