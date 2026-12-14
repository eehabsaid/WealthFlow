"""Which currency tabs the Performance page offers."""
from __future__ import annotations

from typing import Any, Dict, List

from core.services.financial_advisor import advisor_config
from core.services.shared.base_currency import GOLD_PRICE_CURRENCY


def currency_tabs(live_rates: Dict[str, Any], base_code: str, gulf: bool) -> List[str]:
    """The user's own active currencies (base excluded; Gulf users never see the Egyptian pound),
    ordered by value per unit relative to the base (highest first), then by code."""
    active = [c for c in live_rates if c != base_code and not (gulf and c == GOLD_PRICE_CURRENCY)]
    ranked = sorted(active, key=lambda c: (-float(live_rates.get(c, 0.0) or 0.0), c))
    return ranked[: advisor_config.get_int("PERFORMANCE_CURRENCY_COUNT")]
