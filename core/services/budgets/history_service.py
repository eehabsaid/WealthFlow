"""Per-period budget history: saves each budget's limit and spent amount
for every period (month, week or year) so past periods stay visible.

sync() runs when the Budgets page loads. The current period is refreshed
each time. A past period is saved once, and frozen after it ends. A period
that is first saved after it ended is marked as estimated, because the
limit in force at that time is not known.
"""
from calendar import monthrange
from datetime import date, timedelta

from core.models import Budget, BudgetPeriodSnapshot
from core.services.budgets.budget_service import BudgetService

LOOKBACK_DAYS = 5 * 366


def _next_start(period: str, start: date) -> date:
    if period == "weekly":
        return start + timedelta(days=7)
    if period == "yearly":
        return date(start.year + 1, 1, 1)
    return (start.replace(day=1) + timedelta(days=32)).replace(day=1)


class BudgetHistoryService:
    @staticmethod
    def sync(owner, today: date = None) -> None:
        today = today or date.today()
        floor = today - timedelta(days=LOOKBACK_DAYS)
        for budget in Budget.objects.filter(owner=owner).select_related("category", "currency"):
            created = max(budget.created_at.date(), floor)
            start = BudgetService.period_range(budget.period, created)[0]
            current = BudgetService.period_range(budget.period, today)[0]
            while start <= current:
                BudgetHistoryService._capture(budget, start, today)
                start = _next_start(budget.period, start)

    @staticmethod
    def _capture(budget: Budget, start: date, today: date) -> None:
        _, end = BudgetService.period_range(budget.period, start)
        row = BudgetPeriodSnapshot.objects.filter(
            owner=budget.owner, budget=budget, period_start=start,
        ).first()
        if row and row.is_final:
            return
        ended = end < today
        values = {
            "budget_name": budget.name,
            "category_name": budget.category.name if budget.category else "",
            "period": budget.period,
            "period_end": end,
            "currency_code": budget.to_dict()["currency_code"],
            "limit_base": budget.amount_base,
            "spent_base": BudgetService.compute_spent(budget, start),
            "is_final": ended,
        }
        if row is None:
            BudgetPeriodSnapshot.objects.create(
                owner=budget.owner, budget=budget, period_start=start, is_estimated=ended, **values,
            )
        else:
            for field, value in values.items():
                setattr(row, field, value)
            row.save()

    @staticmethod
    def history(owner, year: int, month: int, today: date = None) -> dict:
        BudgetHistoryService.sync(owner, today)
        first = date(year, month, 1)
        last = date(year, month, monthrange(year, month)[1])
        rows = BudgetPeriodSnapshot.objects.filter(
            owner=owner, period_start__gte=first, period_start__lte=last,
        )
        available = [d.strftime("%Y-%m") for d in BudgetPeriodSnapshot.objects.filter(owner=owner).dates("period_start", "month", order="DESC")]
        return {
            "month": first.strftime("%Y-%m"),
            "snapshots": [row.to_dict() for row in rows],
            "available_months": available,
        }
