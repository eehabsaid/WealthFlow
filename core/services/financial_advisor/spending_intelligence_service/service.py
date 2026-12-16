from __future__ import annotations

from datetime import date
from decimal import Decimal

from django.db.models import Count, Sum
from django.db.models.functions import Coalesce

from core.models import Expense
from core.services.balance.net_worth_service import NetWorthService
from core.services.financial_advisor import advisor_config

from .categories import CategoriesMixin
from .insights import InsightsMixin
from .monthly import MonthlyComparisonMixin


class SpendingIntelligenceService(CategoriesMixin, MonthlyComparisonMixin, InsightsMixin):
    def __init__(self, owner, today: date | None = None, net_worth_service: NetWorthService | None = None):
        self.owner = owner
        self.today = today or date.today()
        self.net_worth_service = net_worth_service or NetWorthService(owner)

    def _living_expenses(self):
        """Recurring living costs: one-off asset entries and card-payment mirrors are not spending habits."""
        excluded = advisor_config.get_tuple("EXPENSE_BASELINE_EXCLUDED_SOURCES")
        return Expense.objects.filter(owner=self.owner).exclude(source_type__in=excluded)

    def _system_entries(self) -> dict:
        excluded = advisor_config.get_tuple("EXPENSE_BASELINE_EXCLUDED_SOURCES")
        rows = (
            Expense.objects.filter(owner=self.owner, source_type__in=excluded)
            .values("source_type").annotate(total=Sum("amount_base"), count=Count("id")).order_by("-total")
        )
        by_type = [
            {"source_type": r["source_type"], "total_base": round(self._to_float(r["total"]), 2), "count": int(r["count"])}
            for r in rows
        ]
        return {
            "total_base": round(sum(r["total_base"] for r in by_type), 2),
            "count": sum(r["count"] for r in by_type),
            "by_type": by_type,
        }

    def _to_float(self, value) -> float:
        try:
            return float(value or 0)
        except (TypeError, ValueError):
            return 0.0

    def payload(self) -> dict:
        # 1. Fetch avg_monthly_expenses from NetWorthService to avoid recalculating
        nw_payload = self.net_worth_service.certificate_forecast_payload(today=self.today)
        avg_monthly_expenses = self._to_float(nw_payload.get("avg_monthly_expenses", 0.0))

        # 2. Get total expenses for the dataset to calculate percentages
        total_expenses_agg = self._living_expenses().aggregate(total=Coalesce(Sum('amount_base'), Decimal('0.0')))
        total_expenses = self._to_float(total_expenses_agg['total'])

        # 3. Aggregate categories
        categories, most_frequent = self._build_categories(total_expenses)

        # 4. Largest single expense
        largest_expense = self._largest_expense()

        # 5. Registered Categories for filtering
        registered_categories = self._registered_categories()
        has_uncategorized = self._living_expenses().filter(category__isnull=True).exists()

        # 6. Monthly comparison (overall and by category)
        months, by_category = self._monthly_comparison()
        full_months = self._full_months(months)
        months_needed = advisor_config.get_int("SPENDING_MIN_MONTHS_FOR_INSIGHTS")
        insufficient_history = len(full_months) < months_needed

        # 7. AI Insights & Recommendations
        insights = self._build_insights(months, categories, by_category)
        recommendations = self._build_recommendations(months, categories)

        total_transactions = self._living_expenses().count()
        avg_transactions_per_month = total_transactions / len(months) if len(months) > 0 else 0

        return {
            "as_of": self.today.isoformat(),
            "avg_monthly_expenses": round(avg_monthly_expenses, 2),
            "total_expenses_recorded": round(total_expenses, 2),
            "asset_system_entries": self._system_entries(),
            "total_transactions": total_transactions,
            "avg_transactions_per_month": round(avg_transactions_per_month, 1),
            "months_history": len(months),
            "insights_state": self._insights_state(insufficient_history, insights),
            "insufficient_months_needed": months_needed,
            "categories": categories,
            "registered_categories": registered_categories,
            "has_uncategorized": has_uncategorized,
            "key_findings": {
                "most_frequent": most_frequent,
                "largest_expense": largest_expense
            },
            "monthly_comparison": {
                "months": months,
                "by_category": by_category,
                "insufficient_history": insufficient_history
            },
            "ai_insights": insights,
            "recommended_actions": recommendations
        }
