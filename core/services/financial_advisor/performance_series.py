"""Calendar-day moving averages and trends for the Performance tab (pure functions)."""
from __future__ import annotations

from datetime import date, timedelta
from typing import List, Optional, Sequence


def calendar_moving_average(dates: Sequence[date], values: Sequence[float], window_days: int, decimals: int = 2) -> List[Optional[float]]:
    """Average of the values inside the last `window_days` calendar days.

    None until the history actually spans the full window: a truncated early average would look like
    a real moving average but is not.
    """
    out: List[Optional[float]] = []
    for i, day in enumerate(dates):
        start = day - timedelta(days=window_days - 1)
        if dates[0] > start:
            out.append(None)
            continue
        window = [v for d, v in zip(dates[: i + 1], values[: i + 1]) if d >= start]
        out.append(round(sum(window) / len(window), decimals) if window else None)
    return out


def trend_pct(dates: Sequence[date], values: Sequence[float], days_back: int, today: date) -> Optional[float]:
    """% change from the nearest snapshot at or before today - days_back; None when history is too short."""
    if not dates or not values:
        return None
    target = today - timedelta(days=days_back)
    earlier = [v for d, v in zip(dates, values) if d <= target]
    base = earlier[-1] if earlier else 0.0
    if base <= 0:
        return None
    return round((values[-1] - base) / base * 100.0, 2)


def period_impact(value: float, trend: Optional[float]) -> Optional[float]:
    """Value gained/lost over a period in which the price moved by `trend` %: V - V / (1 + t)."""
    if trend is None:
        return None
    return round(value - value / (1.0 + trend / 100.0), 2)
