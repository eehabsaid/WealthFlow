# pyright: reportMissingTypeStubs=false, reportPrivateUsage=false, reportUnknownParameterType=false, reportUnknownArgumentType=false, reportUnknownLambdaType=false, reportUnknownVariableType=false, reportUnknownMemberType=false, reportMissingParameterType=false, reportIncompatibleMethodOverride=false, reportOptionalMemberAccess=false, reportRedeclaration=false, reportAssignmentType=false
"""Pure scoring/rating math for the portfolio optimizer.

NOTE (200-line file convention): moved verbatim from the former standalone
core/services/financial_advisor/portfolio_optimizer_calculations.py as part
of splitting core/services/financial_advisor/portfolio_optimizer_service.py
(659 lines) into this package. Content is unchanged from the original file.
"""
from typing import Dict, List

from core.services.financial_advisor import advisor_config

def _to_float(value) -> float:
    if value is None:
        return 0.0
    try:
        return float(value)
    except (ValueError, TypeError):
        return 0.0

def allocation_percentages(values: Dict[str, float], total: float) -> Dict[str, float]:
    if total <= 0:
        return {key: 0.0 for key in values}
    return {key: round((val / total) * 100.0, 2) for key, val in values.items()}

def score_range_metric(value_pct: float, low: float, high: float) -> float:
    if low <= value_pct <= high:
        return 100.0
    spread = max(high - low, 1.0)
    if value_pct < low:
        distance = low - value_pct
    else:
        distance = value_pct - high
    penalty = min(100.0, (distance / spread) * 75.0)
    return max(0.0, 100.0 - penalty)

def emergency_fund_months(liquid_value: float, monthly_expenses: float):
    """Months of expenses the liquid money covers; None ("n/a") when there is no expense data to measure against."""
    from core.services.financial_advisor.shared.coverage import coverage_months

    return coverage_months(liquid_value, monthly_expenses)

def score_emergency_fund(months) -> float:
    target = float(advisor_config.get_int("EMERGENCY_FUND_TARGET_MONTHS"))
    if months is None:
        return 0.0
    if months >= target:
        return 100.0
    return max(0.0, min(100.0, (months / target) * 100.0))

def score_diversification(percentages: Dict[str, float]) -> float:
    keys = [key for key in percentages if percentages[key] > 0]
    if not keys:
        return 0.0
    n = float(len(percentages))
    hhi = 0.0
    for value in percentages.values():
        share = (value / 100.0)
        hhi += share * share
    min_hhi = 1.0 / n
    max_hhi = 1.0
    if max_hhi == min_hhi:
        return 100.0
    normalized = (max_hhi - hhi) / (max_hhi - min_hhi)
    return max(0.0, min(100.0, normalized * 100.0))


def highest_appreciating_asset(top_assets: List[dict]) -> dict:
    if not top_assets:
        return {"asset": "-", "gain_pct": 0.0, "gain": 0.0}

    best = max(top_assets, key=lambda item: _to_float(item.get("gain_pct")))
    return {
        "asset": best.get("asset") or "-",
        "gain_pct": round(_to_float(best.get("gain_pct")), 2),
        "gain": round(_to_float(best.get("gain")), 2),
    }

def diversification_rating(
    *,
    asset_classes_owned: int,
    largest_concentration_pct: float,
    liquid_pct: float,
    diversification_metric: float,
) -> str:
    cfg = advisor_config.get_dict("PORTFOLIO_DIVERSIFICATION")
    score = min(cfg["classes_max_points"], max(0, asset_classes_owned - 1))
    score += sum(1 for step in cfg["concentration_steps_pct"] if largest_concentration_pct <= step)
    ideal_low, ideal_high = cfg["cash_ideal_pct"]
    ok_low, ok_high = cfg["cash_ok_pct"]
    if ideal_low <= liquid_pct <= ideal_high:
        score += 2
    elif ok_low <= liquid_pct <= ok_high:
        score += 1
    score += sum(1 for step in cfg["metric_steps"] if diversification_metric >= step)

    excellent, good, moderate = cfg["rating_steps"]
    if score >= excellent:
        return "portfolio_optimizer_diversification_excellent"
    if score >= good:
        return "portfolio_optimizer_diversification_good"
    if score >= moderate:
        return "portfolio_optimizer_diversification_moderate"
    return "portfolio_optimizer_diversification_weak"
