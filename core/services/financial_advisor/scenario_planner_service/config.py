"""Centralized configuration + shared numeric helper for ScenarioPlannerService.

NOTE (200-line file convention): extracted from the original monolithic
core/services/financial_advisor/scenario_planner_service.py (716 lines).
See __init__.py for the full package layout.
"""
from __future__ import annotations

from core.services.financial_advisor import advisor_config


def _to_float(value) -> float:
    try:
        return float(value or 0)
    except (TypeError, ValueError):
        return 0.0


# ── Centralized Financial Configuration ───────────────────────────────────────
# Values come from advisor_config (one place for every tunable number); see that module for meanings.
SCENARIO_PLANNER_CONFIG = {
    "EMERGENCY_FUND_MIN_MONTHS": advisor_config.get_float("SCENARIO_EMERGENCY_MIN_MONTHS"),
    "EMERGENCY_FUND_TARGET_MONTHS": float(advisor_config.get_int("EMERGENCY_FUND_TARGET_MONTHS")),
    "GOAL_PROBABILITY_DROP_THRESHOLD_PCT": advisor_config.get_float("SCENARIO_GOAL_DROP_THRESHOLD_PCT"),
    "DEFAULT_RETIREMENT_AGE": advisor_config.get_int("SCENARIO_DEFAULT_RETIREMENT_AGE"),
    "DEFAULT_WITHDRAWAL_RATE": advisor_config.get_float("SCENARIO_WITHDRAWAL_RATE"),
    "DEBT_TO_INCOME_HIGH_THRESHOLD_PCT": advisor_config.get_float("SCENARIO_DTI_LIMIT_PCT"),
}
