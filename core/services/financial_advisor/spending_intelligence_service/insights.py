from datetime import date
from typing import TYPE_CHECKING, Any, Dict, List

from core.services.financial_advisor import advisor_config

# Category names are user data; the placeholder below is an i18n key the UI translates.
_UNCATEGORIZED_KEY = "spending_intelligence_uncategorized"
# Insight keys whose presence means the history actually shows a movement.
_CHANGE_STATE_KEYS = frozenset({
    "spending_intelligence_insight_increased",
    "spending_intelligence_insight_decreased",
    "spending_intelligence_insight_dominates",
})


class InsightsMixin:
    """AI insight and recommendation generation from category and monthly data."""

    # Contract provided by the composed SpendingIntelligenceService (service.py);
    # declared for type checkers only (no runtime effect).
    if TYPE_CHECKING:
        today: date

    def _build_insights(self, months, categories, by_category):
        """Useful insights whenever the history is sufficient; empty only when it is not.

        With sufficient history the list always carries the month-over-month change (or an
        explicit "stable" note), the top-category share, the largest month-over-month
        category move and the average-per-transaction trend. The caller maps an empty
        list to the explicit insufficient_history state (see service.payload).
        """
        months = self._full_months(months)
        if len(months) < advisor_config.get_int("SPENDING_MIN_MONTHS_FOR_INSIGHTS"):
            return []
        insights: List[Dict[str, Any]] = []
        change_limit = advisor_config.get_float("SPENDING_CHANGE_INSIGHT_PCT")
        if len(months) >= 2:
            self._append_month_over_month_insights(insights, months, change_limit)
        self._append_category_insights(insights, categories, by_category)
        return insights

    def _append_month_over_month_insights(self, insights, months, change_limit):
        last_month, prev_month = months[-1], months[-2]
        if prev_month["total_base"] > 0:
            diff_pct = ((last_month["total_base"] - prev_month["total_base"]) / prev_month["total_base"]) * 100.0
            rounded = round(diff_pct, 1)
            if diff_pct > change_limit:
                insights.append({
                    "key": "spending_intelligence_insight_increased",
                    "params": {"pct": str(rounded)}
                })
            elif diff_pct < -change_limit:
                insights.append({
                    "key": "spending_intelligence_insight_decreased",
                    "params": {"pct": str(round(abs(rounded)))}
                })
            else:
                insights.append({
                    "key": "spending_intelligence_insight_mom_stable",
                    "params": {"pct": str(rounded)}
                })
        if prev_month["count"] > 0 and last_month["count"] > 0 and prev_month["total_base"] > 0:
            prev_avg = prev_month["total_base"] / prev_month["count"]
            last_avg = last_month["total_base"] / last_month["count"]
            insights.append({
                "key": "spending_intelligence_insight_avg_tx",
                "params": {"pct": str(round(((last_avg - prev_avg) / prev_avg) * 100.0, 1))}
            })

    def _append_category_insights(self, insights, categories, by_category):
        # The uncategorized bucket is the absence of a category, not a spending
        # habit: never report it as a top or moving category.
        real = [c for c in categories if c["name"] != _UNCATEGORIZED_KEY]
        if real:
            top_cat = real[0]
            top_pct = str(round(top_cat["percentage"], 1))
            if top_cat["percentage"] > advisor_config.get_float("SPENDING_DOMINANT_CATEGORY_PCT"):
                insights.append({
                    "key": "spending_intelligence_insight_dominates",
                    "params": {"category": top_cat["name"], "pct": top_pct}
                })
            else:
                insights.append({
                    "key": "spending_intelligence_insight_top_category",
                    "params": {"category": top_cat["name"], "pct": top_pct}
                })
        largest = self._largest_category_move(by_category)
        if largest is not None:
            insights.append({
                "key": "spending_intelligence_insight_largest_change_category",
                "params": {"category": largest[0], "pct": str(round(largest[1], 1))}
            })

    def _largest_category_move(self, by_category):
        """(category name, % move) of the biggest completed-month-over-month move, or None."""
        current = (self.today.year, self.today.month)
        best = None
        for entries in by_category.values():
            full = [m for m in entries if (m["year"], m["month"]) < current]
            if len(full) < 2:
                continue
            last_month, prev_month = full[-1], full[-2]
            if prev_month["total_base"] <= 0 or not last_month["category_name"]:
                continue
            pct = ((last_month["total_base"] - prev_month["total_base"]) / prev_month["total_base"]) * 100.0
            if best is None or abs(pct) > abs(best[1]):
                best = (last_month["category_name"] or _UNCATEGORIZED_KEY, pct)
        return best

    def _full_months(self, months):
        """Completed calendar months only: the running month is partial and would look like a drop."""
        current = (self.today.year, self.today.month)
        return [m for m in months if (m["year"], m["month"]) < current]

    def _insights_state(self, insufficient_history: bool, insights) -> str:
        """Explicit history state for the UI: insufficient_history / stable / has_insights."""
        if insufficient_history:
            return "insufficient_history"
        if any(i["key"] in _CHANGE_STATE_KEYS for i in insights):
            return "has_insights"
        return "stable"

    def _build_recommendations(self, months, categories):
        recommendations = []
        months = self._full_months(months)

        if len(categories) > 0:
            top_cat = categories[0]

            # Data-driven recommendations
            recommendations.append({
                "key": "spending_intelligence_rec_food_pct",
                "params": {"pct": str(round(top_cat["percentage"], 1)), "category": top_cat["name"]},
                "priority": "High" if top_cat["percentage"] > advisor_config.get_float("SPENDING_HIGH_PRIORITY_PCT") else "Medium"
            })

            if len(categories) > 1:
                second_cat = categories[1]
                recommendations.append({
                    "key": "spending_intelligence_rec_family_largest",
                    "params": {"category": second_cat["name"]},
                    "priority": "Medium"
                })

        if len(months) >= 2:
            last_month = months[-1]
            prev_month = months[-2]
            if prev_month["total_base"] > 0 and last_month["total_base"] > prev_month["total_base"]:
                diff_pct = ((last_month["total_base"] - prev_month["total_base"]) / prev_month["total_base"]) * 100.0
                recommendations.append({
                    "key": "spending_intelligence_rec_transport_increased",
                    "params": {"pct": str(round(diff_pct, 1))},
                    "priority": "High" if diff_pct > advisor_config.get_float("SPENDING_CHANGE_INSIGHT_PCT") else "Medium"
                })

        if len(categories) >= 3 and categories[0]["percentage"] < advisor_config.get_float("SPENDING_BALANCED_PCT"):
            recommendations.append({
                "key": "spending_intelligence_rec_balanced",
                "params": {},
                "priority": "Low"
            })
        elif len(recommendations) < 3:
            # Add fallback recommendation
            recommendations.append({
                "key": "spending_intelligence_rec_discretionary",
                "params": {},
                "priority": "Low"
            })

        return recommendations
