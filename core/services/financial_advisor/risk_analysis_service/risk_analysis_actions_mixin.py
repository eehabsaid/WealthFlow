"""
NOTE: Part of the risk_analysis_service package (split per the >200-line rule).
RiskActionsMixin turns finalized metric scores into a ranked action list and a
single top-line recommendation. Reads metrics only; never mutates them
(metrics-first, recommendations-second).
"""
from __future__ import annotations

from typing import TYPE_CHECKING, Callable, Dict, List, Tuple

from core.services.financial_advisor import advisor_config
from core.services.financial_advisor.risk_analysis_service.metrics import RiskMetric

_ACTIONS = {
    "bank": ("risk_analysis_action_diversify_certs", "High", "Easy"),
    "liquidity": ("risk_analysis_action_emergency_fund", "High", "Medium"),
    "goal": ("risk_analysis_action_goal_contributions", "Medium", "Easy"),
    "asset": ("risk_analysis_action_rebalance_assets", "High", "Hard"),
    "income": ("risk_analysis_action_income_sources", "Medium", "Hard"),
}


class RiskActionsMixin:
    # Contract provided by the composed RiskAnalysisService (risk_analysis_core.py);
    # declared for type checkers only (no runtime effect).
    if TYPE_CHECKING:
        WEIGHTS: Dict[str, float]
        _determine_level: Callable[[float], Tuple[str, str]]

    def _generate_priority_actions(self, metrics: Dict[str, RiskMetric]) -> List[dict]:
        min_scores = advisor_config.get_dict("RISK_ACTION_MIN_SCORES")
        good_scores = advisor_config.get_dict("RISK_GOOD_SCORES")
        actions = []
        for metric in metrics.values():
            if metric.id not in _ACTIONS or metric.score <= min_scores[metric.id]:
                continue
            title_key, impact, difficulty = _ACTIONS[metric.id]
            # Same engine as the headline and the what-if: points the headline drops when this category hits its target.
            improvement = (metric.score - good_scores[metric.id]) * self.WEIGHTS[metric.id]
            actions.append({
                "title_key": title_key,
                "desc_key": f"{title_key}_desc",
                "impact": impact,
                "impact_key": f"risk_analysis_impact_{impact.lower()}",
                "difficulty": difficulty,
                "difficulty_key": f"risk_analysis_diff_{difficulty.lower()}",
                "improvement": round(improvement, 1),
            })

        actions.sort(key=lambda a: a["improvement"], reverse=True)
        for i, action in enumerate(actions):
            action["priority_num"] = i + 1

        return actions[:4]

    def _generate_overall_recommendation(self, score: float, actions: List[dict]) -> dict:
        level, level_key = self._determine_level(score)
        top_action = actions[0] if actions else None

        return {
            "score_desc_key": f"risk_analysis_overall_{level}",
            "top_action_title_key": top_action["title_key"] if top_action else "risk_analysis_overall_no_action_title",
            "top_action_desc_key": top_action["desc_key"] if top_action else "risk_analysis_overall_no_action_desc"
        }
