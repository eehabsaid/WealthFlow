"""Rule-based comparative financial insights mixin for ScenarioPlannerService.

NOTE (200-line file convention): extracted from the original monolithic
core/services/financial_advisor/scenario_planner_service.py (716 lines).
See __init__.py for the full package layout.
"""
from __future__ import annotations

from typing import TYPE_CHECKING, Any, Dict, List

from core.services.financial_advisor.portfolio_optimizer_service import PortfolioOptimizerService

from .config import _to_float

if TYPE_CHECKING:
    from django.contrib.auth.models import User


class InsightsMixin:
    """Provides generate_insights(); mixed into ScenarioPlannerService."""

    # Contract provided by the composed ScenarioPlannerService (__init__.py);
    # declared for type checkers only (no runtime effect).
    if TYPE_CHECKING:
        config: Dict[str, Any]
        user: User

    def generate_insights(self, baseline: dict, scenario_data: dict) -> List[dict]:
        """Generates rule-based financial insights comparing scenario vs baseline.

        Uses SCENARIO_PLANNER_CONFIG threshold constants for warnings/good news.
        """
        insights: List[dict] = []

        emer_min = _to_float(self.config["EMERGENCY_FUND_MIN_MONTHS"])
        base_cov = _to_float(baseline.get("cash_coverage_months"))
        scen_cov = _to_float(scenario_data.get("cash_coverage_months"))

        # 1. Emergency Fund drop below safe threshold
        if scen_cov < emer_min and base_cov >= emer_min:
            insights.append({
                "severity": "bad",
                "title_key": "scenario_planner_insight_emer_fund_low_title",
                "body_key": "scenario_planner_insight_emer_fund_low_body",
                "params": {"months": str(scen_cov), "min": str(emer_min)},
            })
        elif scen_cov < base_cov and scen_cov >= emer_min:
            insights.append({
                "severity": "warn",
                "title_key": "scenario_planner_insight_emer_fund_reduced_title",
                "body_key": "scenario_planner_insight_emer_fund_reduced_body",
                "params": {"months": str(scen_cov)},
            })

        # 2. Goal probability drop
        base_goal_pct = _to_float(baseline.get("goal_achievement_pct"))
        scen_goal_pct = _to_float(scenario_data.get("goal_achievement_pct"))
        goal_drop_limit = _to_float(self.config["GOAL_PROBABILITY_DROP_THRESHOLD_PCT"])

        if (base_goal_pct - scen_goal_pct) >= goal_drop_limit:
            insights.append({
                "severity": "warn",
                "title_key": "scenario_planner_insight_goal_risk_title",
                "body_key": "scenario_planner_insight_goal_risk_body",
                "params": {"drop_pt": str(round(base_goal_pct - scen_goal_pct, 1))},
            })

        # 3. Gold allocation band check
        gold_band = PortfolioOptimizerService.RECOMMENDED_BANDS["gold"]
        gold_min = gold_band.min_pct
        scen_gold_pct = _to_float(scenario_data.get("gold_allocation_pct"))
        if 0 < scen_gold_pct < gold_min:
            insights.append({
                "severity": "warn",
                "title_key": "scenario_planner_insight_gold_low_title",
                "body_key": "scenario_planner_insight_gold_low_body",
                "params": {"pct": str(scen_gold_pct), "min": str(gold_min)},
            })

        # 4. Debt increase notice
        base_debt = _to_float(baseline.get("total_debt"))
        scen_debt = _to_float(scenario_data.get("total_debt"))
        if scen_debt > base_debt:
            debt_diff = scen_debt - base_debt
            insights.append({
                "severity": "warn",
                "title_key": "scenario_planner_insight_debt_added_title",
                "body_key": "scenario_planner_insight_debt_added_body",
                "params": {"added_debt": str(round(debt_diff, 2))},
            })

        # 5. Net worth positive growth despite events
        base_nw = _to_float(baseline.get("net_worth_12m"))
        scen_nw = _to_float(scenario_data.get("net_worth_12m"))
        if scen_nw > base_nw:
            nw_diff = scen_nw - base_nw
            insights.append({
                "severity": "good",
                "title_key": "scenario_planner_insight_nw_growth_title",
                "body_key": "scenario_planner_insight_nw_growth_body",
                "params": {"diff": str(round(nw_diff, 2))},
            })

        if not insights:
            insights.append({
                "severity": "good",
                "title_key": "scenario_planner_insight_stable_title",
                "body_key": "scenario_planner_insight_stable_body",
                "params": {},
            })

        for item in insights:
            stem = item["title_key"].removesuffix("_title")
            item["impact_key"], item["action_key"], item["alternative_key"] = (f"{stem}_{part}" for part in ("impact", "action", "alternative"))
            item["params"].update(self._insight_extra_params(baseline, scenario_data))
        return insights

    def _insight_extra_params(self, baseline: dict, scenario_data: dict) -> dict:
        from core.services.shared.base_currency import get_user_base_code
        from core.services.financial_advisor import advisor_config

        gold_band = PortfolioOptimizerService.RECOMMENDED_BANDS["gold"]
        return {
            "base": str(_to_float(baseline.get("cash_coverage_months"))),
            "max": str(gold_band.max_pct),
            "currency": get_user_base_code(self.user),
            "dti": str(advisor_config.get_float("SCENARIO_DTI_LIMIT_PCT")),
            "added_debt": f"{_to_float(scenario_data.get('total_debt')) - _to_float(baseline.get('total_debt')):,.2f}",
            "diff": f"{_to_float(scenario_data.get('net_worth_12m')) - _to_float(baseline.get('net_worth_12m')):,.2f}",
        }

