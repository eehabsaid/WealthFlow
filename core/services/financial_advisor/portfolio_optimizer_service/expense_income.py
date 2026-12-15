"""Monthly expense baseline, income, and upcoming certificate maturity.

NOTE (200-line file convention): part of the split of
core/services/financial_advisor/portfolio_optimizer_service.py (659 lines).
"""
from __future__ import annotations

from datetime import date, timedelta
from typing import TYPE_CHECKING, Tuple

from core.models import BankCertificate, _is_certificate_active

from core.services.financial_advisor.shared import get_expense_baseline

from .shared import _to_float

if TYPE_CHECKING:
    from core.services.balance.net_worth_service import NetWorthService
    from django.contrib.auth.models import User


class ExpenseIncomeMixin:
    # Contract provided by the composed PortfolioOptimizerService (__init__.py);
    # declared for type checkers only (no runtime effect).
    if TYPE_CHECKING:
        owner: "User"
        today: date
        net_worth: "NetWorthService"
        _monthly_expenses_override: float | None

    def _month_expense_baseline(self) -> Tuple[float, int]:
        baseline = get_expense_baseline(self.owner, self.today)
        return baseline.amount, baseline.months_used

    def _monthly_expense_average(self) -> float:
        if hasattr(self, "_monthly_expenses_override") and self._monthly_expenses_override is not None:
            return max(0.0, self._monthly_expenses_override)
        return self._month_expense_baseline()[0]

    def _latest_monthly_income(self) -> float:
        from core.services.salary.salary_service import get_current_monthly_salary
        salary_value = get_current_monthly_salary(self.owner)
        certificate_income = _to_float(self.net_worth.advisor_components().get("certificate_interest_total_base"))
        return salary_value + certificate_income

    def _upcoming_certificate_maturity_base(self, comp: dict, days: int = 90) -> float:
        from core.services.shared.base_currency import get_user_base_code

        rates = comp.get("rates", {})
        end_date = self.today + timedelta(days=days)
        total = 0.0

        certs = BankCertificate.objects.select_related("currency").filter(owner=self.owner)
        for cert in certs:
            if not _is_certificate_active(cert) or not cert.expiry_date:
                continue
            if cert.expiry_date < self.today or cert.expiry_date > end_date:
                continue

            code = str(cert.currency.code if cert.currency else "").upper() or get_user_base_code(self.owner)
            amount = _to_float(cert.amount)
            total += amount * (_to_float(rates.get(code)) or 0.0)

        return total
