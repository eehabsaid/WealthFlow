from __future__ import annotations

import calendar

from django.db.models import Sum

from core.models import Expense
from core.services.financial_advisor import advisor_config
from core.services.financial_advisor.overview_service.context import OverviewContext


def gather_subservice_payloads(ctx: OverviewContext) -> None:
    """Phase 1: Gather all sub-service payloads."""
    service = ctx.service
    ctx.portfolio_comp = service.net_worth_service.portfolio_components()
    ctx.cash_flow_payload = service.cash_flow_service.payload()
    ctx.wealth_growth_payload = service.wealth_growth_service.payload()
    ctx.portfolio_payload = service.portfolio_service.payload()
    ctx.goal_payload = service.goal_service.payload()
    ctx.risk_payload = service.risk_service.payload()

    ctx.current_nw = float(ctx.wealth_growth_payload.get("current_net_worth", 0.0))


def extract_portfolio_metrics(ctx: OverviewContext) -> None:
    """Phase 2: Extract metrics from Portfolio Optimizer."""
    ctx.portfolio_health = ctx.portfolio_payload.get("health", {})
    ctx.health_score = float(ctx.portfolio_health.get("score", 0.0))
    ctx.expense_baseline = ctx.portfolio_payload.get("expense_baseline", {})
    ctx.avg_monthly_expenses = float(ctx.expense_baseline.get("avg_monthly_expenses", 0.0))
    ctx.emergency_months = float(ctx.expense_baseline.get("emergency_fund_months") or 0.0)
    ctx.diversification = ctx.portfolio_payload.get("diversification", {})
    ctx.diversification_rating = ctx.diversification.get("portfolio_diversification_rating", "")
    ctx.largest_asset_concentration = ctx.diversification.get("largest_asset_concentration", {})


def extract_cash_flow_metrics(ctx: OverviewContext) -> None:
    """Phase 3: Extract metrics from Cash Flow Forecast."""
    ctx.current_cash = float(ctx.cash_flow_payload.get("checkpoints", {}).get("current", 0.0))
    ctx.expected_change_30d = float(ctx.cash_flow_payload.get("day_checkpoints", {}).get("days_30", 0.0)) - ctx.current_cash
    ctx.largest_event = ctx.cash_flow_payload.get("summary", {}).get("largest_cash_event", {})
    ctx.nearest_maturity = ctx.cash_flow_payload.get("summary", {}).get("nearest_certificate_maturity", {})


def extract_wealth_growth_metrics(ctx: OverviewContext) -> None:
    """Phase 4: Extract metrics from Wealth Growth Projections."""
    ctx.expected_growth_pct = float(ctx.wealth_growth_payload.get("summary", {}).get("expected_growth_pct", 0.0))
    ctx.expected_net_worth_1y = float(ctx.wealth_growth_payload.get("checkpoints", {}).get("month_12", 0.0))
    # A growth % is only meaningful with a positive base and recorded spending.
    ctx.has_growth_basis = ctx.current_nw > 0 and ctx.avg_monthly_expenses > 0
    # Months-of-expenses figures mean nothing without recorded expenses.
    ctx.has_expense_baseline = ctx.avg_monthly_expenses > 0


def extract_goal_metrics(ctx: OverviewContext) -> None:
    """Phase 5: Extract metrics from Goal Planning."""
    ctx.goal_summary = ctx.goal_payload.get("summary", {})
    ctx.goals_total = ctx.goal_summary.get("total_goals", 0)
    ctx.goals_completed = ctx.goal_summary.get("achieved_goals", 0)
    ctx.goals_on_track = ctx.goal_summary.get("on_track_goals", 0)
    ctx.goals_needs_attention = ctx.goal_summary.get("needs_attention_goals", 0)
    ctx.goals_delayed = ctx.goal_summary.get("at_risk_goals", 0)
    ctx.goal_progress_pct = ctx.goal_summary.get("overall_progress_pct", 0)


def build_risk_block(ctx: OverviewContext) -> dict:
    """Risk card data taken from the Risk tab payload (same score, same level)."""
    payload = ctx.risk_payload
    if payload.get("is_empty"):
        return {"has_data": False, "target_tab": "risk-analysis"}
    breakdown = payload.get("breakdown", [])
    highest = max(breakdown, key=lambda row: row.get("score", 0.0), default=None)
    return {
        "has_data": True,
        "score": payload.get("risk_score", {}).get("score"),
        "level_key": payload.get("risk_score", {}).get("level_key"),
        "highest_risk_category_key": highest["label_key"] if highest else None,
        "target_tab": "risk-analysis",
    }


def build_top_appreciating_asset(ctx: OverviewContext) -> dict | None:
    best = ctx.portfolio_payload.get("concentration", {}).get("highest_appreciating_asset", {})
    if not best or best.get("asset") in (None, "", "-") or float(best.get("gain_pct") or 0) <= 0:
        return None
    return {"name": best["asset"], "growth_pct": best["gain_pct"]}


def extract_spending_trend(ctx: OverviewContext) -> None:
    """Phase 6: Extract spending trend from Cash Flow Timeline first month."""
    ctx.timeline = ctx.cash_flow_payload.get("timeline", [])
    service = ctx.service
    today = service.today
    excluded = advisor_config.get_tuple("EXPENSE_BASELINE_EXCLUDED_SOURCES")
    spent = Expense.objects.filter(
        owner=service.owner, date__gte=today.replace(day=1), date__lte=today
    ).exclude(source_type__in=excluded).aggregate(total=Sum("amount_base"))["total"]
    ctx.this_month_spending = float(spent or 0.0)

    # Month to date versus the baseline for the same elapsed share of the month (not a projection).
    days_in_month = calendar.monthrange(today.year, today.month)[1]
    expected_so_far = ctx.avg_monthly_expenses * today.day / days_in_month
    ctx.spending_increase = 0.0
    if expected_so_far > 0:
        ctx.spending_increase = ((ctx.this_month_spending - expected_so_far) / expected_so_far) * 100.0
