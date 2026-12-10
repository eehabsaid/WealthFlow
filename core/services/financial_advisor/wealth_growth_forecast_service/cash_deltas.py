"""Cumulative cash effect of what-if changes on the month grid (pure, unit-testable)."""
from __future__ import annotations

from typing import Iterable, List


def cumulative_cash_deltas(horizon: int, recurring: Iterable[dict], lumps: Iterable[dict]) -> List[float]:
    """Return horizon+1 cumulative deltas; index m = total change in cash at the end of month m.

    recurring: {"start_month": int, "end_month": int | None, "monthly_delta": float}; the amount lands at
    the end of every month from start_month to end_month inclusive (month 1 is the first future month).
    lumps: {"month_index": int, "amount": float}; visible from that month onward (month 0 = right now).
    """
    per_month = [0.0] * (horizon + 1)
    for effect in recurring:
        start = max(1, int(effect.get("start_month", 1)))
        end = effect.get("end_month")
        last = horizon if end is None else min(horizon, int(end))
        for month in range(start, last + 1):
            per_month[month] += float(effect.get("monthly_delta", 0.0))
    for lump in lumps:
        month = int(lump.get("month_index", 0))
        if 0 <= month <= horizon:
            per_month[month] += float(lump.get("amount", 0.0))
    total, out = 0.0, []
    for amount in per_month:
        total += amount
        out.append(round(total, 2))
    return out
