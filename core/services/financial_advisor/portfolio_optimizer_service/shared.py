"""Shared primitives for the portfolio optimizer package.

NOTE (200-line file convention): part of the split of
core/services/financial_advisor/portfolio_optimizer_service.py (659 lines).
Kept separate from __init__.py so mixin modules can import `_to_float` and
`AllocationBand` without creating a circular import with the umbrella
__init__.py (which imports the mixins).
"""
from __future__ import annotations

from dataclasses import dataclass
from typing import Dict


def _to_float(value) -> float:
    try:
        return float(value or 0)
    except (TypeError, ValueError):
        return 0.0


@dataclass(frozen=True)
class AllocationBand:
    min_pct: float
    max_pct: float


class _BandsFromConfig(Dict[str, AllocationBand]):
    """Class-level attribute that reads advisor_config.PORTFOLIO_BANDS on every access (works on class and instance).

    Subclasses dict so the class-attribute assignment in the composed service
    type-checks as Dict[str, AllocationBand] (the mixins' contract) while
    ``__get__`` still recomputes from config on every attribute access.
    """

    def __init__(self) -> None:
        super().__init__()

    def __get__(self, instance, owner) -> Dict[str, AllocationBand]:
        from core.services.financial_advisor import advisor_config

        return {key: AllocationBand(*band) for key, band in advisor_config.get_dict("PORTFOLIO_BANDS").items()}
