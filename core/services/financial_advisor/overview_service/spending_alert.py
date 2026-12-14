"""Overview spending alert: this month's real spending against ONE usual (baseline) month."""
from __future__ import annotations

import calendar
from datetime import date

from core.services.financial_advisor import advisor_config


def evaluate_spending(spent: float, baseline: float, today: date) -> dict:
    """Decide whether to warn.

    Warns when month-to-date spending already exceeds a full usual month by the configured margin, or, after the
    configured minimum number of elapsed days, when the linear run-rate projection exceeds the usual month by the
    configured margin. No history (baseline <= 0) never warns. mode is None, "month_exceeded" or "projected".
    """
    result = {"mode": None, "level": None, "pct": None, "spent": round(spent, 2), "baseline": round(baseline, 2)}
    if baseline <= 0:
        return result
    exceed_pct = (spent / baseline - 1.0) * 100.0
    days_in_month = calendar.monthrange(today.year, today.month)[1]
    projected_pct = (spent / max(today.day, 1) * days_in_month / baseline - 1.0) * 100.0
    if exceed_pct > advisor_config.get_float("OVERVIEW_SPENDING_EXCEED_PCT"):
        result.update(mode="month_exceeded", pct=exceed_pct)
    elif today.day >= advisor_config.get_int("OVERVIEW_SPENDING_PROJECTION_MIN_DAYS") and projected_pct > advisor_config.get_float(
        "OVERVIEW_SPENDING_PROJECTION_PCT"
    ):
        result.update(mode="projected", pct=projected_pct)
    if result["mode"]:
        danger = advisor_config.get_float("OVERVIEW_SPENDING_DANGER_PCT")
        result["level"] = "danger" if result["pct"] >= danger else "warning"
        result["pct"] = round(result["pct"], 1)
    return result
