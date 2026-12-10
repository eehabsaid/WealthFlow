"""Explicit month grid 0..N shared by the wealth-growth series, What-If and Scenario Planner.

Index 0 is today (current month, now). Index m is the END of the calendar month m months ahead.
"""
from __future__ import annotations

import calendar
from datetime import date
from typing import Dict, List


def add_months(base: date, months: int) -> date:
    index = base.month - 1 + months
    year = base.year + index // 12
    month = index % 12 + 1
    return date(year, month, min(base.day, calendar.monthrange(year, month)[1]))


def month_end_for_index(today: date, month_index: int) -> date:
    if month_index <= 0:
        return today
    target = add_months(date(today.year, today.month, 1), month_index)
    return date(target.year, target.month, calendar.monthrange(target.year, target.month)[1])


def month_key(day: date) -> str:
    return f"{day.year:04d}-{day.month:02d}"


def cash_at_month(timeline: List[dict], today: date, month_index: int, current_cash: float) -> float:
    """Ending cash of month `month_index`, looked up by calendar month (never by list position)."""
    if month_index <= 0 or not timeline:
        return current_cash
    wanted = month_key(month_end_for_index(today, month_index))
    by_month: Dict[str, float] = {str(item.get("month")): float(item.get("ending_cash") or 0.0) for item in timeline}
    if wanted in by_month:
        return by_month[wanted]
    earlier = [key for key in by_month if key < wanted]
    return by_month[max(earlier)] if earlier else current_cash
