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
    # Minimum share of a card's height its content must fill (1.0 = no empty whitespace).
    # Cards in a row stretch to the tallest; below this share the row shows dead space.
    "OVERVIEW_CARD_MIN_FILL_SHARE": 0.5,
    # Maximum share of a card's height allowed as one internal dead gap between two
    # stacked blocks. Catches cards whose content is pinned top/bottom with a hole
    # between them (the span-based fill share cannot see that hole).
    "OVERVIEW_CARD_MAX_INTERNAL_GAP_SHARE": 0.25,
}
