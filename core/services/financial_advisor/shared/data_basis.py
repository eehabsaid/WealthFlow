"""The "Data basis" strip shown on every advisor tab: the two numbers all tabs share."""
from __future__ import annotations

from datetime import date

from core.services.financial_advisor.shared.coverage import coverage_months
from core.services.financial_advisor.shared.expense_baseline import get_expense_baseline


def build_data_basis(owner, today: date | None = None) -> dict:
    """Monthly-expense baseline (last full months, one-offs excluded) and liquid assets (cash + banks + certificates)."""
    from core.services.balance.net_worth_service import NetWorthService  # lazy: avoids a circular import at startup

    baseline = get_expense_baseline(owner, today)
    liquid = NetWorthService(owner).advisor_components()["liquid_cash_certificates_base"]
    return {
        "monthly_expenses": baseline.as_dict(),
        "liquid_assets": {"amount": round(float(liquid), 2)},
        "emergency_fund_months": coverage_months(liquid, baseline.amount),
    }
