from __future__ import annotations

from core.services.financial_advisor import advisor_config
from core.services.financial_advisor.overview_service.context import OverviewContext

_HEALTH_LEVELS = (
    (90, "overview_legend_excellent"),
    (75, "overview_legend_good"),
    (60, "overview_legend_average"),
)


def _health_status_key(score: float) -> str:
    return next(
        (key for floor, key in _HEALTH_LEVELS if score >= floor),
        "overview_legend_needs_attention",
    )


def _diversification_suffix(rating: str) -> str:
    if "moderate" in rating:
        return "moderate"
    if "good" in rating or "excellent" in rating:
        return "well"
    return "concentrated"


def build_executive_summary(ctx: OverviewContext) -> None:
    """Phase 8: Structured AI summary parameters (text comes only from i18n keys; numbers match the cards)."""
    target_months = advisor_config.get_int("EMERGENCY_FUND_TARGET_MONTHS")
    diversification = _diversification_suffix(ctx.diversification_rating)

    if not ctx.has_expense_baseline:
        liquidity = "no_data"
    elif ctx.emergency_months >= target_months:
        liquidity = "good"
    else:
        liquidity = "low"

    if ctx.goals_total == 0:
        goals = "none"
    elif ctx.goals_on_track + ctx.goals_completed == ctx.goals_total:
        goals = "all_on_track"
    else:
        goals = "some_track"

    rec_paragraphs = [
        {
            "key": f"overview_rec_liquidity_{liquidity}",
            "params": {"months": round(ctx.emergency_months, 1)},
        },
        {
            "key": f"overview_rec_diversification_{diversification}",
            "params": {
                "asset_class_key": ctx.largest_asset_concentration.get(
                    "label_key", "portfolio_optimizer_asset_cash"
                )
            },
        },
        {
            "key": f"overview_rec_goals_{goals}",
            "params": {
                "on_track": ctx.goals_on_track + ctx.goals_completed,
                "total": ctx.goals_total,
                "needs_attention": ctx.goals_needs_attention,
            },
        },
    ]

    liquidity_status = {"no_data": "no_data", "good": "sufficient", "low": "limited"}[
        liquidity
    ]
    ctx.executive_summary = {
        "health_score": round(ctx.health_score),
        "health_status_key": _health_status_key(ctx.health_score),
        "yoy_growth": round(ctx.expected_growth_pct, 1),
        "emergency_months": (
            round(ctx.emergency_months, 1) if ctx.has_expense_baseline else None
        ),
        "liquidity_status_key": f"overview_liquidity_{liquidity_status}",
        "diversification_status_key": f"overview_diversification_{diversification}",
        "goals_total": ctx.goals_total,
        "goals_on_track": ctx.goals_on_track + ctx.goals_completed,
        "spending_increase_pct": round(ctx.spending_increase, 1),
        "recommendation_paragraphs": rec_paragraphs,
    }
