"""Shared money-amount parsing for the balance endpoints: Decimal, finite, with an explicit sign rule.

Every balance-moving record (transfer, credit card payment, renewal fee, bank interest) must go through here,
so a negative / zero / non-numeric amount can never reach the apply / reverse logic and move money backwards.
"""
from decimal import Decimal, InvalidOperation


def parse_amount(raw, *, positive=True, error_key="amount_must_be_positive"):
    """Return a finite Decimal: > 0 when positive=True, >= 0 otherwise. Raises ValueError(error_key)."""
    try:
        value = Decimal(str(0 if raw in (None, "") else raw))
    except (InvalidOperation, ValueError):
        raise ValueError(error_key) from None
    if not value.is_finite() or (value <= 0 if positive else value < 0):
        raise ValueError(error_key)
    return value
