"""
NOTE: Part of the cash_flow_forecast_service package split (see helpers.py
docstring for the 200-line-per-file convention this package follows).

summary_phase: standalone phase functions (no class state) that turn the
flattened timeline_events/checkpoints produced by TimelineMixin into the
payload's "summary" and "warnings" blocks. Kept free of self/mixin state
so they're independently testable; called from core.py's payload().
"""

from __future__ import annotations

from datetime import date
from typing import Dict, List, Optional

from core.services.financial_advisor import advisor_config

from .helpers import to_float


RECURRING_TYPES = ("salary", "rental_income", "expenses", "mortgage_payment", "certificate_interest")


def one_off_events(timeline_events: List[dict]) -> List[dict]:
    return [event for event in timeline_events if event["type"] not in RECURRING_TYPES]


def largest_positive_event(timeline_events: List[dict]) -> Optional[dict]:
    return max(
        [event for event in timeline_events if event["amount"] > 0],
        key=lambda event: event["amount"],
        default=None,
    )


def largest_expense_event(timeline_events: List[dict]) -> Optional[dict]:
    """Largest real, dated one-off expense. The monthly average is reported separately."""
    return max(
        [event for event in one_off_events(timeline_events) if event["amount"] < 0],
        key=lambda event: abs(event["amount"]),
        default=None,
    )


def nearest_maturity_event(timeline_events: List[dict]) -> Optional[dict]:
    maturity_events = [event for event in timeline_events if event["type"] == "certificate_maturity"]
    return min(maturity_events, key=lambda event: event["date"], default=None)


def lowest_balance(timeline: List[dict], current_cash: float, today: date) -> dict:
    low = min(timeline, key=lambda item: to_float(item.get("ending_cash")), default=None)
    if low is None or to_float(low.get("ending_cash")) > current_cash:
        return {"amount": round(current_cash, 2), "month": f"{today.year:04d}-{today.month:02d}"}
    return {"amount": round(to_float(low.get("ending_cash")), 2), "month": low.get("month")}


def build_summary(timeline_events: List[dict], positive_event: Optional[dict],
                   expense_event: Optional[dict], maturity_event: Optional[dict], today: date,
                   monthly_spending: float = 0.0, lowest: Optional[dict] = None) -> dict:
    total_increase = sum(event["amount"] for event in timeline_events if event["amount"] > 0)
    total_decrease = abs(sum(event["amount"] for event in timeline_events if event["amount"] < 0))
    net_change = total_increase - total_decrease
    count = advisor_config.get_int("CASHFLOW_LARGEST_EVENTS_COUNT")
    largest = sorted(one_off_events(timeline_events), key=lambda event: abs(event["amount"]), reverse=True)[:count]

    return {
        "expected_increase": round(total_increase, 2),
        "expected_decrease": round(total_decrease, 2),
        "net_cash_change": round(net_change, 2),
        "estimated_monthly_spending": round(monthly_spending, 2),
        "lowest_balance": lowest or {"amount": 0.0, "month": ""},
        "largest_events": [
            {"type": event["type"], "amount": round(event["amount"], 2), "date": event["date"]} for event in largest
        ],
        "largest_cash_event": {
            "type": positive_event["type"] if positive_event else "none",
            "amount": round(to_float(positive_event["amount"]) if positive_event else 0.0, 2),
            "date": positive_event["date"] if positive_event else "",
        },
        "nearest_certificate_maturity": {
            "amount": round(to_float(maturity_event["amount"]) if maturity_event else 0.0, 2),
            "date": maturity_event["date"] if maturity_event else "",
            "days_left": (date.fromisoformat(maturity_event["date"]) - today).days if maturity_event else None,
        },
        "largest_planned_expense": {
            "type": expense_event["type"] if expense_event else "none",
            "amount": round(abs(to_float(expense_event["amount"])) if expense_event else 0.0, 2),
            "date": expense_event["date"] if expense_event else "",
        },
    }


def build_warnings(current_cash: float, cash_365: float, timeline_events: List[dict], maturity_event: Optional[dict],
                    today: date, lowest: dict, missing_rates: List[str]) -> List[Dict[str, str]]:
    warnings: List[Dict[str, str]] = []
    window = advisor_config.get_int("CASHFLOW_WARNING_WINDOW_DAYS")

    if to_float(lowest.get("amount")) < 0:
        warnings.append({"level": "danger", "key": "cash_flow_warning_negative_balance", "month": str(lowest.get("month"))})

    floor = advisor_config.get_float("CASHFLOW_DECREASE_FLOOR_SHARE")
    if current_cash > 0 and cash_365 < current_cash * floor:
        warnings.append({"level": "warning", "key": "cash_flow_warning_decrease_significant"})

    # Largest expense INSIDE the warning window (not just the single largest of the whole year).
    upcoming = [
        event for event in one_off_events(timeline_events)
        if event["amount"] < 0 and 0 <= (date.fromisoformat(event["date"]) - today).days <= window
    ]
    biggest = max(upcoming, key=lambda event: abs(event["amount"]), default=None)
    share = advisor_config.get_float("CASHFLOW_LARGE_EXPENSE_SHARE")
    if biggest is not None and abs(biggest["amount"]) > max(current_cash * share, 1):
        warnings.append({"level": "danger", "key": "cash_flow_warning_large_expense"})

    if maturity_event is not None:
        days_to_maturity = (date.fromisoformat(maturity_event["date"]) - today).days
        if days_to_maturity <= advisor_config.get_int("CASHFLOW_MATURITY_SOON_DAYS"):
            warnings.append({"level": "info", "key": "cash_flow_warning_maturity_soon"})

    for code in missing_rates:
        warnings.append({"level": "warning", "key": "cash_flow_warning_missing_rate", "currency": code})

    if not warnings:
        warnings.append({"level": "success", "key": "cash_flow_warning_healthy"})

    return warnings
