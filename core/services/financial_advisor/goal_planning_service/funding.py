"""Priority-then-target-date funding waterfall: statuses that add up with the summary."""

from __future__ import annotations

from typing import List

from core.services.financial_advisor import advisor_config

from .context import GoalCalc

_PRIORITY_RANK = {"High": 0, "Medium": 1, "Low": 2}


def _funding_key(goal: GoalCalc) -> tuple:
    return (
        _PRIORITY_RANK.get(goal.priority, 3),
        goal.target_date or "9999-12-31",
        goal.id,
    )


def apply_funding_waterfall(goals: List[GoalCalc], monthly_capacity_base: float) -> None:
    """Fund goals in order from the monthly capacity and set each goal's final status."""
    min_coverage = advisor_config.get_float("GOAL_MIN_COVERAGE_NEEDS_ATTENTION")
    remaining_capacity = max(0.0, monthly_capacity_base)
    order = 0

    for goal in goals:
        if goal.status == "achieved":
            goal.funding_state, goal.coverage_pct = "achieved", 100.0
            continue
        if goal.status == "unknown":
            goal.funding_state = "unknown"
            continue
        if goal.status == "critical":
            goal.funding_state = "overdue"
            continue

    for goal in sorted((g for g in goals if g.status not in ("achieved", "unknown", "critical")), key=_funding_key):
        required = goal.monthly_required_base
        funded = min(required, remaining_capacity)
        remaining_capacity = max(0.0, remaining_capacity - funded)
        order += 1
        goal.funding_order = order
        goal.funded_monthly_base = round(funded, 2)
        coverage = 1.0 if required <= 0 else funded / required
        goal.coverage_pct = round(coverage * 100.0, 2)
        goal.monthly_surplus_base = round(funded - required, 2)

        if funded <= 0:
            goal.funding_state = "none"
            goal.status, goal.status_key = "at_risk", "goal_planning_status_at_risk"
        elif coverage < 1.0:
            goal.funding_state = "partial"
            if coverage >= min_coverage:
                goal.status, goal.status_key = "watch", "goal_planning_status_needs_attention"
            else:
                goal.status, goal.status_key = "at_risk", "goal_planning_status_at_risk"
        else:
            goal.funding_state = "full"
            behind = goal.elapsed_pct is not None and goal.progress_pct < goal.elapsed_pct
            if behind:
                goal.status, goal.status_key = "watch", "goal_planning_status_needs_attention"
            else:
                goal.status, goal.status_key = "on_track", "goal_planning_status_on_track"
