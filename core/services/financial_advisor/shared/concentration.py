"""ONE concentration engine for Portfolio, Risk, Opportunities and Overview (audit item A9).

Four named measures, each with its own scope and threshold, so screens can never contradict each other:
asset_class (share of gross assets), fixed_asset (inside fixed assets), bank and currency (of liquid holdings).
"""
from __future__ import annotations

from typing import Dict, List

from core.services.financial_advisor import advisor_config


def _largest(rows: List[dict], total_key: str = "value") -> float:
    total = sum(float(r[total_key]) for r in rows)
    return (float(rows[0][total_key]) / total * 100.0) if rows and total > 0 else 0.0


def concentration_report(class_pct: Dict[str, float], fixed_values: Dict[str, float],
                         bank_exposure: List[dict], currency_exposure: List[dict]) -> dict:
    limits = advisor_config.get_dict("RISK_CONCENTRATION_THRESHOLDS")
    fixed_total = sum(fixed_values.values())
    class_key = max(class_pct, key=lambda k: class_pct[k], default="")
    fixed_key = max(fixed_values, key=lambda k: fixed_values[k], default="")
    measures = {
        "asset_class": {
            "key": class_key, "pct": round(class_pct.get(class_key, 0.0), 2),
            "limit_pct": advisor_config.get_float("PORTFOLIO_CLASS_CONCENTRATION_PCT"),
        },
        "fixed_asset": {
            "key": fixed_key, "pct": round(fixed_values.get(fixed_key, 0.0) / fixed_total * 100.0, 2) if fixed_total > 0 else 0.0,
            "limit_pct": limits["asset"] * 100.0,
        },
        "bank": {"key": bank_exposure[0]["bank_name"] if bank_exposure else "", "pct": round(_largest(bank_exposure), 2),
                 "limit_pct": limits["bank"] * 100.0},
        "currency": {"key": currency_exposure[0]["code"] if currency_exposure else "", "pct": round(_largest(currency_exposure), 2),
                     "limit_pct": limits["currency"] * 100.0},
    }
    exceeded = [name for name, m in measures.items() if m["pct"] > m["limit_pct"]]
    return {"measures": measures, "exceeded": exceeded}
