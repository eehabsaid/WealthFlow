from __future__ import annotations

from typing import Any, Dict

from core.services.financial_advisor import advisor_config


class GoldGrowthMixin:
    """Gold monthly growth: capped, damped and config-driven (a 30-day trend is never extrapolated flat)."""

    def _gold_monthly_growth_rate(self, portfolio: Dict[str, Any]) -> float:
        w30, w90, wma = advisor_config.get_numbers("WEALTH_GOLD_TREND_WEIGHTS")
        gap_share = advisor_config.get_float("WEALTH_GOLD_MA_GAP_MONTHLY_SHARE")
        return (
            (portfolio["gold_trend_30"] / 100.0) * w30
            + (portfolio["gold_trend_90"] / 100.0 / 3.0) * w90
            + (portfolio["gold_ma_gap_pct"] / 100.0 * gap_share) * wma
        )

    def _scenario_gold_rate(self, base_rate: float, scenario: str, portfolio: Dict[str, Any]) -> float:
        a = advisor_config.get_dict("WEALTH_SCENARIO_ASSUMPTIONS")[scenario]
        scaled = base_rate * a["gold_rate_scale"]
        low, high = a["gold_monthly_min_pct"] / 100.0, a["gold_monthly_max_pct"] / 100.0
        return max(low, min(high, scaled))

    def _project_gold(self, current_value: float, months_ahead: int, monthly_rate: float) -> float:
        if current_value <= 0 or months_ahead <= 0:
            return max(0.0, current_value)
        damping = advisor_config.get_float("WEALTH_GOLD_DAMPING")
        value = current_value
        for step in range(months_ahead):
            value *= 1.0 + monthly_rate * (damping ** step)
        return max(0.0, value)
