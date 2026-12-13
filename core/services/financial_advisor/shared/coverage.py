"""ONE shared cash-coverage definition for the whole advisor (decision D1).

coverage_months = liquid money (cash + banks + certificates, gold excluded)
                  / monthly expense baseline.

Every tab and service that shows "months of expenses covered" must use this,
so Overview, Risk, Portfolio, What-If and Scenario Planner all agree.
"""

from __future__ import annotations

from core.services.financial_advisor.shared.expense_baseline import (
    get_expense_baseline,
)


def liquid_assets_base(owner, today=None) -> float:
    """Liquid money: cash + banks + certificates, gold excluded."""
    from core.services.balance.net_worth_service import (
        NetWorthService,
    )  # lazy: avoids a circular import

    comp = NetWorthService(owner).advisor_components()
    return float(comp.get("liquid_cash_certificates_base") or 0.0)


def coverage_months(liquid_assets: float, expense_baseline: float) -> float | None:
    """Months of expenses covered by liquid money. None when there is no baseline."""
    if expense_baseline is None or expense_baseline <= 0:
        return None
    return round(max(0.0, float(liquid_assets)) / float(expense_baseline), 1)


def get_coverage(owner, today=None) -> dict:
    """Liquid assets, expense baseline and coverage months in one call."""
    baseline = get_expense_baseline(owner, today)
    liquid = liquid_assets_base(owner, today)
    return {
        "liquid_assets": round(liquid, 2),
        "expense_baseline": baseline.amount,
        "coverage_months": coverage_months(liquid, baseline.amount),
    }


def baseline_amount(owner, today=None) -> float:
    """The shared monthly-expense baseline amount (0.0 when unknown)."""
    return get_expense_baseline(owner, today).amount
