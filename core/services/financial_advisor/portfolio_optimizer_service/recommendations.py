"""Rule-based recommendations derived from allocation percentages.

Every threshold is the same band the allocation cards display (advisor_config.PORTFOLIO_BANDS),
and concentration comes from the one shared concentration engine.
"""
from __future__ import annotations

from typing import TYPE_CHECKING, Dict, List

from core.services.financial_advisor import advisor_config

from .shared import _to_float

if TYPE_CHECKING:
    from .shared import AllocationBand

_PRIORITY_RANK = {"high": 0, "medium": 1, "low": 2, "info": 3}


class RecommendationsMixin:
    # Contract provided by the composed PortfolioOptimizerService (__init__.py);
    # declared for type checkers only (no runtime effect).
    if TYPE_CHECKING:
        RECOMMENDED_BANDS: Dict[str, "AllocationBand"]

    def _recommendations(self, percentages: Dict[str, float], emergency_months: float | None,
                         concentration: dict | None = None) -> List[dict]:
        recommendations: List[dict] = []

        def add(key: str, severity: str, metric_value: float | None = None):
            if any(item["key"] == key for item in recommendations):
                return
            recommendations.append({
                "key": key,
                "severity": severity,
                "severity_key": f"portfolio_optimizer_severity_{severity}",
                "metric_value": round(metric_value, 2) if metric_value is not None else None,
            })

        bands = self.RECOMMENDED_BANDS
        pct = {key: _to_float(percentages.get(key)) for key in bands}
        target = advisor_config.get_int("EMERGENCY_FUND_TARGET_MONTHS")
        emergency_low = emergency_months is not None and emergency_months < target

        if emergency_low:
            add("portfolio_optimizer_rec_emergency_fund_low", "high", emergency_months)
        # Idle cash is only advice when the emergency fund is already covered (no contradictory pair).
        if pct["cash"] > bands["cash"].max_pct and not emergency_low:
            add("portfolio_optimizer_rec_cash_too_high", "medium", pct["cash"])
        if pct["gold"] < bands["gold"].min_pct:
            add("portfolio_optimizer_rec_gold_too_low", "medium", pct["gold"])
        if pct["gold"] > bands["gold"].max_pct:
            add("portfolio_optimizer_rec_gold_too_high", "medium", pct["gold"])
        if pct["real_estate"] > bands["real_estate"].max_pct:
            add("portfolio_optimizer_rec_real_estate_too_high", "medium", pct["real_estate"])
        elif pct["real_estate"] >= bands["real_estate"].min_pct:
            add("portfolio_optimizer_rec_real_estate_strength", "info", pct["real_estate"])
        if pct["vehicles"] > bands["vehicles"].max_pct:
            add("portfolio_optimizer_rec_vehicles_too_high", "low", pct["vehicles"])
        if pct["certificates"] > bands["certificates"].max_pct:
            add("portfolio_optimizer_rec_certificates_too_high", "medium", pct["certificates"])

        conc = concentration or {}
        exceeded = conc.get("exceeded", [])
        if exceeded:
            worst = max((conc["measures"][name] for name in exceeded), key=lambda m: m["pct"])
            add("portfolio_optimizer_rec_concentration_risk", "medium", worst["pct"])
        else:
            add("portfolio_optimizer_rec_no_concentration_risk", "info",
                max((m["pct"] for m in (concentration or {}).get("measures", {}).values()), default=0.0))

        if all(item["severity"] == "info" for item in recommendations) and len(recommendations) == 1 and not exceeded:
            add("portfolio_optimizer_rec_well_positioned", "info")

        recommendations.sort(key=lambda item: _PRIORITY_RANK.get(str(item.get("severity")), 99))
        return recommendations
