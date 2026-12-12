"""Central tunable values for every Financial Advisor service.

Each value can be overridden from Django settings (ADVISOR_<NAME>) or the
environment (WEALTHFLOW_ADVISOR_<NAME>). Defaults are documented inline.
"""
from __future__ import annotations

import json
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
    # ── Risk analysis ──────────────────────────────────────────────────────
    # Weight of each category in the headline risk score (must add up to 1).
    "RISK_WEIGHTS": {"liquidity": 0.25, "bank": 0.15, "asset": 0.15, "currency": 0.15, "income": 0.15, "goal": 0.15},
    # Score (0-100, lower is safer) of a category that meets its target; also the what-if target state.
    "RISK_GOOD_SCORES": {"liquidity": 5.0, "bank": 10.0, "asset": 10.0, "currency": 10.0, "income": 10.0, "goal": 5.0},
    # Share of the largest bank / fixed asset / currency above which concentration risk starts rising.
    "RISK_CONCENTRATION_THRESHOLDS": {"bank": 0.33, "asset": 0.40, "currency": 0.50},
    # Share of the largest holding above which the reason text says "high" instead of "moderate".
    "RISK_CONCENTRATION_HIGH_PCT": {"bank": 0.50, "asset": 0.60, "currency": 0.80},
    # Liquidity risk as a piecewise-linear curve: (months of expenses, risk score).
    "RISK_LIQUIDITY_POINTS": ((0.0, 100.0), (3.0, 60.0), (6.0, 5.0)),
    # Months of expenses below which the liquidity reason reads "high" (moderate between this and the target).
    "RISK_LIQUIDITY_HIGH_MONTHS": 3.0,
    # Income-stability risk curve: (share of income not from salary in %, risk score).
    "RISK_INCOME_POINTS": ((0.0, 60.0), (15.0, 10.0)),
    # Score used when a category cannot be measured: no expense data / no income / nothing held.
    "RISK_NO_EXPENSE_SCORE": 30.0,
    "RISK_NO_INCOME_SCORE": 80.0,
    "RISK_EMPTY_SCORE": 5.0,
    # Goal risk = progress risk * this weight + at-risk-goal share * (1 - this weight).
    "RISK_GOAL_PROGRESS_WEIGHT": 0.4,
    # Headline levels: score <= LOW_MAX is low, <= MODERATE_MAX moderate, above that high.
    "RISK_LEVEL_LOW_MAX": 33.33,
    "RISK_LEVEL_MODERATE_MAX": 66.66,
    # A priority action is suggested only when its category score is above this value.
    # A risk finding is listed when its category score reaches this value (currency_good_max: good-news finding at or below).
    "RISK_FINDING_SCORES": {"bank": 50.0, "asset": 50.0, "currency_good_max": 40.0},
    # Stress tests: share of foreign-currency value lost/gained, gold and real-estate price drops, months of salary lost.
    "RISK_STRESS_SHOCKS": {"usd_up": 0.20, "gold_down": -0.15, "real_estate_down": -0.10, "salary_loss_months": 6.0},
    # ── Wealth growth forecast ────────────────────────────────────────────
    # What happens to a certificate's principal at maturity when nothing else is chosen:
    # "reinvest" = rolled into a new certificate at the same rate, "cashout" = stays as cash.
    "WEALTH_CERTIFICATE_DEFAULT_MODE": "reinvest",
    # Per-scenario assumptions. gold_rate_scale multiplies the gold monthly trend; gold_monthly_min/max_pct bound it;
    # fixed_asset_annual_pct is yearly appreciation of owned fixed assets; expense_growth_annual_pct is yearly inflation
    # of spending; certificate_rate_factor scales the rate earned on rolled-over certificates.
    "WEALTH_SCENARIO_ASSUMPTIONS": {
        "conservative": {"gold_rate_scale": 0.5, "gold_monthly_min_pct": -1.0, "gold_monthly_max_pct": 0.5,
                         "fixed_asset_annual_pct": 0.0, "expense_growth_annual_pct": 12.0, "certificate_rate_factor": 0.8},
        "expected": {"gold_rate_scale": 1.0, "gold_monthly_min_pct": -1.0, "gold_monthly_max_pct": 1.0,
                     "fixed_asset_annual_pct": 3.0, "expense_growth_annual_pct": 8.0, "certificate_rate_factor": 1.0},
        "optimistic": {"gold_rate_scale": 1.5, "gold_monthly_min_pct": -1.0, "gold_monthly_max_pct": 1.5,
                       "fixed_asset_annual_pct": 6.0, "expense_growth_annual_pct": 5.0, "certificate_rate_factor": 1.1},
    },
    # Gold trend weights: (30-day trend, 90-day trend per month, moving-average gap).
    "WEALTH_GOLD_TREND_WEIGHTS": (0.55, 0.30, 0.15),
    # Share of the moving-average gap assumed to close each month.
    "WEALTH_GOLD_MA_GAP_MONTHLY_SHARE": 0.5,
    # Each later month keeps this share of the previous month's gold rate (trends fade, they are not extrapolated).
    "WEALTH_GOLD_DAMPING": 0.85,
    # ── Cash flow forecast ───────────────────────────────────────────────
    # Warning window in days: a big expense is only a warning when it falls inside it.
    "CASHFLOW_WARNING_WINDOW_DAYS": 60,
    # A single expense above this share of current cash triggers the "large expense" warning.
    "CASHFLOW_LARGE_EXPENSE_SHARE": 0.20,
    # Cash ending the year below this share of today's cash triggers the "decrease" warning.
    "CASHFLOW_DECREASE_FLOOR_SHARE": 0.85,
    # A certificate maturing within this many days is flagged.
    "CASHFLOW_MATURITY_SOON_DAYS": 45,
    # How many one-off events the "Largest one-off events" list shows.
    "CASHFLOW_LARGEST_EVENTS_COUNT": 5,
    # ── Spending intelligence ────────────────────────────────────────────
    # A full month versus the previous full month: change above this % is reported as an increase or decrease.
    "SPENDING_CHANGE_INSIGHT_PCT": 15.0,
    # One category above this share of living costs is reported as dominating.
    "SPENDING_DOMINANT_CATEGORY_PCT": 40.0,
    # Top category share above this is a High priority recommendation (below it Medium).
    "SPENDING_HIGH_PRIORITY_PCT": 30.0,
    # Top category share below this (with 3+ categories) is called balanced.
    "SPENDING_BALANCED_PCT": 30.0,
    # Overview alert: spending this month so far versus the baseline for the same elapsed days.
    "OVERVIEW_SPENDING_ALERT_PCT": 15.0,
    # Overview: a mortgage installment is an alert only when it is due within this many days.
    "OVERVIEW_MORTGAGE_DUE_DAYS": 7,
    # ── Portfolio optimizer ──────────────────────────────────────────────
    # Recommended share (%) of GROSS assets per class: (min, max). Advice and the displayed band use these same values.
    "PORTFOLIO_BANDS": {
        "cash": (20.0, 40.0), "certificates": (15.0, 35.0), "gold": (10.0, 20.0),
        "real_estate": (30.0, 60.0), "vehicles": (0.0, 15.0), "other_assets": (0.0, 15.0),
    },
    # Largest single asset class (% of gross assets) above which concentration is flagged.
    "PORTFOLIO_CLASS_CONCENTRATION_PCT": 50.0,
    # A class outside its band by at most this many points is "warning", further away is "danger".
    "PORTFOLIO_STATUS_WARNING_DISTANCE": 2.0,
    # Health score weights (must add up to 1) and the cash / fixed-asset ranges (%) that score 100.
    "PORTFOLIO_HEALTH_WEIGHTS": {"liquidity": 0.25, "fixed": 0.20, "gold": 0.15, "emergency": 0.20, "diversification": 0.20},
    "PORTFOLIO_HEALTH_RANGES": {"liquidity": (15.0, 30.0), "fixed": (40.0, 70.0)},
    # Health labels: score at or above each value gets that label (excellent, good, average).
    "PORTFOLIO_HEALTH_LEVELS": (90.0, 75.0, 60.0),
    # Bonus points (max) for a positive monthly surplus, and the liquidity score floor when cash is high but the emergency fund is met.
    "PORTFOLIO_SURPLUS_BONUS_MAX": 4.0,
    "PORTFOLIO_HIGH_LIQUIDITY_SCORE": (88.0, 0.65, 18.0),
    # AI chat: how many days ahead the commitments (bills, renewals, due dates) context covers.
    "AI_COMMITMENTS_WINDOW_DAYS": 90,
    # ── Performance analytics ────────────────────────────────────────────
    # History window (days) loaded for gold and currency series; moving averages use calendar days inside it.
    "PERFORMANCE_HISTORY_DAYS": 365,
    "PERFORMANCE_MA_SHORT_DAYS": 7,
    "PERFORMANCE_MA_LONG_DAYS": 30,
    # Trend periods (days) reported; a period with no snapshot that old is "n/a", never 0.
    "PERFORMANCE_TREND_DAYS": (7, 30, 90),
    # How many currency tabs Currency Analysis offers (the user's own active currencies, base excluded).
    "PERFORMANCE_CURRENCY_COUNT": 3,
    # Display order preference among the user's active currencies (others follow alphabetically).
    "PERFORMANCE_CURRENCY_PRIORITY": ("USD", "EUR", "SAR", "AED", "GBP", "EGP"),
    # Diversification rating: points for asset classes owned (1 point per class above one, max 3), for the largest class
    # share (<= each step in %: 3, 2, 1 points), for cash share (inside ideal range 2 points, inside ok range 1),
    # for the diversification metric (>= each step: 2, 1); total points >= each step is excellent, good, moderate.
    "PORTFOLIO_DIVERSIFICATION": {
        "classes_max_points": 3, "concentration_steps_pct": (35.0, 50.0, 65.0),
        "cash_ideal_pct": (15.0, 35.0), "cash_ok_pct": (10.0, 45.0),
        "metric_steps": (75.0, 55.0), "rating_steps": (8, 6, 4),
    },
    # Goal insight "good progress" is shown at or above this overall progress (%).
    "GOAL_GOOD_PROGRESS_PCT": 70.0,
    # Income stability level: score >= first value is Healthy, >= second Moderate, below Weak.
    "RISK_INCOME_LEVEL_STEPS": (60.0, 40.0),
    # Scenario planner advice: keep debt-to-income under this share (%).
    "SCENARIO_DTI_LIMIT_PCT": 40.0,
    # ── Scenario planner ─────────────────────────────────────────────────
    # Emergency fund below this many months of expenses is a scenario warning.
    "SCENARIO_EMERGENCY_MIN_MONTHS": 3.0,
    # Goal achievement probability dropping by more than this many points is flagged.
    "SCENARIO_GOAL_DROP_THRESHOLD_PCT": 10.0,
    # Retirement age used when the user has no birthday or the scenario sets no target age.
    "SCENARIO_DEFAULT_RETIREMENT_AGE": 60,
    # Safe withdrawal rate (share of the nest egg per year). The nest egg is annual expenses / this rate.
    "SCENARIO_WITHDRAWAL_RATE": 0.04,
    "RISK_ACTION_MIN_SCORES": {"bank": 40.0, "liquidity": 40.0, "goal": 50.0, "asset": 60.0, "income": 50.0},
}


def _freeze(value: object) -> object:
    if isinstance(value, list):
        return tuple(_freeze(v) for v in value)
    return value


def _coerce(default: object, raw: str) -> object:
    if isinstance(default, dict):
        return json.loads(raw)
    if isinstance(default, tuple) and default and isinstance(default[0], tuple):
        return _freeze(json.loads(raw))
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


def get_dict(name: str) -> dict:
    return dict(get(name))  # type: ignore[arg-type]


def get_points(name: str) -> tuple[tuple[float, float], ...]:
    return tuple((float(x), float(y)) for x, y in get(name))  # type: ignore[union-attr]
