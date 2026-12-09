"""Central tunable values for every Financial Advisor service.

Each value can be overridden from Django settings (ADVISOR_<NAME>) or the
environment (WEALTHFLOW_ADVISOR_<NAME>). Defaults are documented inline.
"""
from __future__ import annotations

import os

from django.conf import settings

_DEFAULTS: dict[str, object] = {
    # Number of full calendar months averaged for the shared monthly-expense baseline.
    "EXPENSE_BASELINE_MONTHS": 3,
    # Expense.source_type values that are one-off / double-counted, not living costs.
    # credit_card_payment mirrors card purchases that are already recorded as expenses.
    "EXPENSE_BASELINE_EXCLUDED_SOURCES": (
        "asset_renovation",
        "asset_acquisition_cost",
        "asset_furniture",
        "credit_card_payment",
    ),
    # Emergency fund target in months of expenses (risk + portfolio advice).
    "EMERGENCY_FUND_TARGET_MONTHS": 6,
    # A goal funded at least this share of what it needs each month is "needs attention", below it "at risk".
    "GOAL_MIN_COVERAGE_NEEDS_ATTENTION": 0.5,
}


def _coerce(default: object, raw: str) -> object:
    if isinstance(default, tuple):
        return tuple(p.strip() for p in raw.split(",") if p.strip())
    return type(default)(raw)


def get(name: str) -> object:
    key = name.upper()
    default = _DEFAULTS[key]
    env = os.environ.get(f"WEALTHFLOW_ADVISOR_{key}")
    if env not in (None, ""):
        return _coerce(default, env)
    return getattr(settings, f"ADVISOR_{key}", default)


def get_int(name: str) -> int:
    return int(get(name))  # type: ignore[arg-type]


def get_tuple(name: str) -> tuple[str, ...]:
    return tuple(get(name))  # type: ignore[arg-type]


def get_float(name: str) -> float:
    return float(get(name))  # type: ignore[arg-type]
