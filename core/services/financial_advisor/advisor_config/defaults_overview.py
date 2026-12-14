"""Overview tab defaults."""
from __future__ import annotations

DEFAULTS: dict[str, object] = {
    # Spending alert: warn when month-to-date spending is already this % above one full usual (baseline) month.
    "OVERVIEW_SPENDING_EXCEED_PCT": 10.0,
    # ...or, after this many elapsed days of the month, when the run-rate projection is this % above the usual month.
    "OVERVIEW_SPENDING_PROJECTION_MIN_DAYS": 10,
    "OVERVIEW_SPENDING_PROJECTION_PCT": 15.0,
    # The alert becomes "danger" instead of "warning" at this % above the usual month.
    "OVERVIEW_SPENDING_DANGER_PCT": 30.0,
    # A mortgage installment is an alert only when it is due within this many days.
    "OVERVIEW_MORTGAGE_DUE_DAYS": 7,
}
