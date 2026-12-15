from datetime import date
from typing import TYPE_CHECKING

from core.services.financial_advisor import advisor_config


class InsightsMixin:
    """AI insight and recommendation generation from category and monthly data."""

    # Contract provided by the composed SpendingIntelligenceService (service.py);
    # declared for type checkers only (no runtime effect).
    if TYPE_CHECKING:
        today: date

    def _build_insights(self, months, categories):
        insights = []

        months = self._full_months(months)
        change_limit = advisor_config.get_float("SPENDING_CHANGE_INSIGHT_PCT")
        if len(months) >= 2:
            last_month = months[-1]
            prev_month = months[-2]
            if prev_month["total_base"] > 0:
                diff_pct = ((last_month["total_base"] - prev_month["total_base"]) / prev_month["total_base"]) * 100.0

                if diff_pct > change_limit:
                    insights.append({
                        "key": "spending_intelligence_insight_increased",
                        "params": {"pct": str(round(diff_pct, 1))}
                    })
                elif diff_pct < -change_limit:
                    insights.append({
                        "key": "spending_intelligence_insight_decreased",
                        "params": {"pct": str(round(abs(diff_pct), 1))}
                    })

        if len(categories) > 0:
            top_cat = categories[0]
            if top_cat["percentage"] > advisor_config.get_float("SPENDING_DOMINANT_CATEGORY_PCT"):
                insights.append({
                    "key": "spending_intelligence_insight_dominates",
                    "params": {"category": top_cat["name"], "pct": str(round(top_cat["percentage"], 1))}
                })

        return insights

    def _full_months(self, months):
        """Completed calendar months only: the running month is partial and would look like a drop."""
        current = (self.today.year, self.today.month)
        return [m for m in months if (m["year"], m["month"]) < current]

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
