"""Which currency tabs the Performance page offers: the viewer's own exposure only.

The tabs are never taken from the global rate table: a currency appears only when
the viewer actually holds or spends it (balances, bank certificates, goals,
expenses, salary). Fixed assets and mortgages carry no currency of their own
(they are valued in the base currency), so they only ever add to the base,
which the tabs exclude by definition.
"""
from __future__ import annotations

from typing import Dict, List

from django.db.models import Sum

from core.services.financial_advisor import advisor_config
from core.services.shared.base_currency import NON_MONEY_CURRENCY_CODES, base_rates, get_user_base_code


def user_currency_exposure(owner) -> Dict[str, float]:
    """Base-currency value of the owner's own money, per currency code.

    The base currency and non-money catalog entries (GOLD) are left out: the
    Performance tabs are foreign currencies against the base.
    """
    from core.models import (
        BankCertificate,
        BalanceEntry,
        Expense,
        Goal,
        SalaryEntry,
    )

    rates = base_rates(owner)
    base_code = get_user_base_code(owner)
    exposure: Dict[str, float] = {}

    def add(code, amount) -> None:
        code = str(code or "").strip().upper()
        if not code or code == base_code or code in NON_MONEY_CURRENCY_CODES:
            return
        rate = float(rates.get(code, 0.0) or 0.0)
        exposure[code] = exposure.get(code, 0.0) + float(amount or 0.0) * rate

    # Salary has no currency of its own: it is paid in the company's salary currency.
    sources = (
        BalanceEntry.objects.filter(owner=owner).values("currency__code").annotate(total=Sum("amount")),
        BankCertificate.objects.filter(owner=owner).values("currency__code").annotate(total=Sum("amount")),
        Goal.objects.filter(owner=owner).values("currency__code").annotate(total=Sum("target_amount")),
        Expense.objects.filter(owner=owner).values("currency__code").annotate(total=Sum("amount")),
        SalaryEntry.objects.filter(company__owner=owner)
        .values("company__current_salary_currency__code")
        .annotate(total=Sum("paid")),
    )
    for rows in sources:
        for row in rows:
            code = row.get("currency__code") or row.get("company__current_salary_currency__code")
            add(code, row["total"])
    return exposure


def currency_tabs(exposure: Dict[str, float], base_code: str) -> List[str]:
    """The owner's currencies ranked by base-currency exposure (highest first), then by code."""
    ranked = sorted(
        (code for code in exposure if code != base_code),
        key=lambda code: (-exposure[code], code),
    )
    return ranked[: advisor_config.get_int("PERFORMANCE_CURRENCY_COUNT")]
