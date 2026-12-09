"""ONE shared monthly-expense baseline for the whole app (decision D1).

Average of the last N FULL calendar months, dividing by the number of months
in the window (zero-expense months count). One-off/system rows listed in
advisor_config are excluded. With fewer full months than N the available full
months are used; with none, the current month is pro-rated by elapsed days.
"""
from __future__ import annotations

import calendar
from dataclasses import asdict, dataclass, field
from datetime import date

from django.db.models import Sum

from core.models import Expense
from core.services.financial_advisor import advisor_config


@dataclass(frozen=True)
class ExpenseBaseline:
    amount: float
    months_used: int
    excluded_types: tuple[str, ...] = field(default_factory=tuple)
    basis: str = "none"  # full_months | prorated_current | none

    def as_dict(self) -> dict:
        data = asdict(self)
        data["excluded_types"] = list(self.excluded_types)
        return data


def _shift_month(year: int, month: int, delta: int) -> tuple[int, int]:
    index = year * 12 + (month - 1) + delta
    return index // 12, index % 12 + 1


def _total(owner, start: date, end: date, excluded: tuple[str, ...]) -> float:
    qs = Expense.objects.filter(owner=owner, date__gte=start, date__lte=end)
    qs = qs.exclude(source_type__in=excluded)
    return float(qs.aggregate(t=Sum("amount_base"))["t"] or 0)


def get_expense_baseline(owner, today: date | None = None) -> ExpenseBaseline:
    today = today or date.today()
    excluded = advisor_config.get_tuple("EXPENSE_BASELINE_EXCLUDED_SOURCES")
    wanted = max(1, advisor_config.get_int("EXPENSE_BASELINE_MONTHS"))

    first_exp = (
        Expense.objects.filter(owner=owner).order_by("date").values_list("date", flat=True).first()
    )
    if first_exp is None:
        return ExpenseBaseline(0.0, 0, excluded, "none")

    # First FULL month with history: the month after the first expense unless it starts on day 1.
    fy, fm = first_exp.year, first_exp.month
    if first_exp.day != 1:
        fy, fm = _shift_month(fy, fm, 1)
    cy, cm = today.year, today.month
    available = (cy * 12 + cm) - (fy * 12 + fm)
    months = min(wanted, max(available, 0))

    if months == 0:
        start = date(cy, cm, 1)
        spent = _total(owner, start, today, excluded)
        days_in_month = calendar.monthrange(cy, cm)[1]
        amount = spent / max(today.day, 1) * days_in_month
        return ExpenseBaseline(round(amount, 2), 0, excluded, "prorated_current")

    sy, sm = _shift_month(cy, cm, -months)
    ey, em = _shift_month(cy, cm, -1)
    start = date(sy, sm, 1)
    end = date(ey, em, calendar.monthrange(ey, em)[1])
    return ExpenseBaseline(round(_total(owner, start, end, excluded) / months, 2), months, excluded, "full_months")
