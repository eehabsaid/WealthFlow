"""Categories 1 and 7 (projection) and the vague questions of 16. Net worth and its parts come from the app's wealth-growth payload (the same
figures the screen shows); the cash projection comes from the Cash Flow calculator itself (compute_custom_cash_projection, base-currency scope)."""

from __future__ import annotations

import calendar
from datetime import date
from itertools import combinations

from ai.training.services import phrasing
from ai.training.services.fam_util import dec, expand, money, nonzero, percent

PARTS = ("liquid_cash", "certificates", "gold", "fixed_assets")
MONTHS_AHEAD = (1, 2, 3, 6, 12)


def _now(user) -> dict:
    from core.services.financial_advisor.registry import get_financial_advisor_payload

    payload = get_financial_advisor_payload("wealth_growth", user) or {}
    points = ((payload.get("series") or {}).get("expected") or {}).get("points") or []
    return points[0] if points and not payload.get("is_empty") else {}


def _part_label(key: str, lang: str):
    return phrasing.concept(f"wealth_growth_component_{key}", lang)


def _projection(user, months: int = 1):
    from core.services.financial_advisor.cash_flow_forecast_service.custom_projection import compute_custom_cash_projection

    today = date.today()
    years, month = divmod(today.month - 1 + months, 12)
    target = date(today.year + years, month + 1, calendar.monthrange(today.year + years, month + 1)[1])
    try:
        return target, compute_custom_cash_projection(user, today, target)
    except Exception:   # a forecast that cannot be computed proves nothing
        return target, None


def _net_worth_kinds(now: dict, rng, langs) -> list:
    """Questions about how the net worth is made up (every figure is from the screen's payload, or arithmetic on it)."""
    total = now.get("net_worth")
    parts = {key: now[key] for key in PARTS if nonzero([now.get(key)])}
    if not nonzero([total]) or not parts:
        return []

    def ask(base, intent, values, slots=lambda lang: {"x": "y"}):
        return expand(base, intent, rng, langs, values, slots, category="overview")

    out = ask("networth_breakdown", "networth_breakdown", [money(total), *(money(v) for v in parts.values())])
    for key, value in parts.items():
        def named(lang, key=key):
            return {"part": _part_label(key, lang)}
        out += ask(f"networth_share:{key}", "networth_share", [money(value), percent(value, total)], named)
        out += ask(f"networth_without:{key}", "networth_without", [money(dec(total) - dec(value))], named)
    ranked = sorted(parts.values(), key=dec, reverse=True)
    if len(ranked) > 1 and dec(ranked[0]) > dec(ranked[1]):
        out += ask("networth_largest", "networth_largest", [money(ranked[0])])
    for (first, one), (second, two) in combinations(parts.items(), 2):
        out += ask(f"networth_pair:{first}:{second}", "networth_pair", [money(dec(one) + dec(two))],
                   lambda lang, a=first, b=second: {"a": _part_label(a, lang), "b": _part_label(b, lang)})
    return out


def train(user, langs, rng) -> list:
    out, now = [], _now(user)
    if nonzero([now.get("net_worth")]):
        out += expand("networth", "networth", rng, langs, [money(now["net_worth"])], lambda l: {"x": "y"}, category="overview", level="simple")
    out += _net_worth_kinds(now, rng, langs)
    for months in MONTHS_AHEAD:
        target, proj = _projection(user, months)
        if not proj or not nonzero([proj["projected_balance"]]):
            continue

        def when(lang, target=target):
            return {"date": f"{target.day} {phrasing.month(lang, target.year, target.month)}"}

        out += expand(f"cash_projection:{target.isoformat()}", "cash_projection", rng, langs, [money(proj["projected_balance"])], when,
                      category="cash_flow", level="complex")
        out += expand(f"cash_change:{target.isoformat()}", "cash_change", rng, langs,
                      [money(proj["starting_balance"]), money(proj["projected_balance"])], when, category="cash_flow", level="complex")
    return out


def evaluate(user, langs, rng) -> list:
    out, now = [], _now(user)
    for key in PARTS:
        if nonzero([now.get(key)]):
            out += expand(f"networth_part:{key}", "networth_part", rng, langs, [money(now[key])], lambda l, k=key: {"part": _part_label(k, l)},
                          category="overview", prefix="eval:")
    _, proj = _projection(user)
    if proj and nonzero([proj["starting_balance"]]):
        out += expand("cash_now", "cash_now", rng, langs, [money(proj["starting_balance"])], lambda l: {"x": "y"}, category="cash_flow", prefix="eval:")
    return out
