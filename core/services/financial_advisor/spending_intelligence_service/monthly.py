from decimal import Decimal
from typing import TYPE_CHECKING, Any, Callable

from django.db.models import Count, Sum
from django.db.models.functions import Coalesce

if TYPE_CHECKING:
    from django.db.models import QuerySet


class MonthlyComparisonMixin:
    """Monthly totals overall and broken down by category."""

    # Contract provided by the composed SpendingIntelligenceService (service.py);
    # declared for type checkers only (no runtime effect).
    if TYPE_CHECKING:
        _living_expenses: Callable[[], QuerySet]
        _to_float: Callable[[Any], float]

    def _monthly_comparison(self):
        months = []
        monthly_qs = self._living_expenses().values('year', 'month').annotate(
            total_base=Coalesce(Sum('amount_base'), Decimal('0.0')),
            count=Count('id')
        ).order_by('year', 'month')

        for item in monthly_qs:
            months.append({
                "year": item['year'],
                "month": item['month'],
                "total_base": round(self._to_float(item['total_base']), 2),
                "count": int(item['count'])
            })

        by_category = {}
        monthly_cat_qs = self._living_expenses().values('year', 'month', 'category_id').annotate(
            total_base=Coalesce(Sum('amount_base'), Decimal('0.0')),
            count=Count('id')
        ).order_by('year', 'month')

        for item in monthly_cat_qs:
            cat_key = str(item['category_id']) if item['category_id'] is not None else "uncategorized"
            if cat_key not in by_category:
                by_category[cat_key] = []
            by_category[cat_key].append({
                "year": item['year'],
                "month": item['month'],
                "total_base": round(self._to_float(item['total_base']), 2),
                "count": int(item['count'])
            })

        return months, by_category
