"""
NOTE: Part of the risk_analysis_service package (split per the >200-line rule).
RiskWhatIfMixin projects the headline risk score if one category reached its
target score. It uses the very same weighted sum as the headline, so a what-if
can never contradict the headline or the priority actions.
"""
from __future__ import annotations

from typing import TYPE_CHECKING, Dict, List

from core.services.financial_advisor import advisor_config
from core.services.financial_advisor.risk_analysis_service.metrics import RiskMetric

_ACTIONS = (
    ("liquidity", "bi-shield-check", "risk_analysis_whatif_act_emer"),
    ("asset", "bi-pie-chart", "risk_analysis_whatif_act_asset"),
    ("bank", "bi-bank", "risk_analysis_whatif_act_bank"),
    ("income", "bi-briefcase", "risk_analysis_whatif_act_inc"),
)


class RiskWhatIfMixin:
    # Contract provided by the composed RiskAnalysisService (risk_analysis_core.py);
    # declared for type checkers only (no runtime effect).
    if TYPE_CHECKING:
        WEIGHTS: Dict[str, float]

    def _weighted_score(self, scores: Dict[str, float]) -> float:
        return sum(scores[key] * weight for key, weight in self.WEIGHTS.items())

    def _what_if_sensitivities(self, base_score: float, metrics: Dict[str, RiskMetric], comp: dict) -> List[dict]:
        targets = advisor_config.get_dict("RISK_GOOD_SCORES")
        base_scores = {key: metric.score for key, metric in metrics.items()}
        sensitivities = []
        for key, icon, action_key in _ACTIONS:
            already_met = base_scores[key] <= targets[key]
            projected_scores = dict(base_scores, **{key: min(base_scores[key], targets[key])})
            projected = round(self._weighted_score(projected_scores), 1)
            sensitivities.append({
                "icon": icon,
                "action_key": action_key,
                "title_key": f"{action_key}_desc",
                "current_score": base_score,
                "projected_score": projected,
                "change": round(projected - base_score, 1),
                "already_met": already_met,
            })
        return sensitivities
