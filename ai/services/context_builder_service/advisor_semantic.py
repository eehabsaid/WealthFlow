"""Semantic matching of advisor services (backlog item 2).

Used only when nothing matched lexically and no business-data provider matched, i.e.
exactly where the builder would otherwise dump the 4 DEFAULT_CORE_SERVICES payloads.
Cost: one query embedding (shared LRU with provider scoring) + one-time embedding of the
11 descriptions (cached in-process). Any embedding failure returns [] -> old default."""

from __future__ import annotations

import logging

logger = logging.getLogger(__name__)

MAX_SEMANTIC_ADVISORS = 2
_PREFIX = "advisor:"  # keeps candidate-cache keys apart from provider keys

ADVISOR_SERVICE_DESCRIPTIONS: dict[str, str] = {
    "overview": "overall financial health score, net worth summary, key indicators and alerts",
    "cash_flow": "monthly cash flow forecast, income versus outgoings, upcoming bills and runway",
    "wealth_growth": "long term wealth growth projection, compounding, future net worth forecast",
    "portfolio_optimizer": "portfolio allocation across asset classes, diversification, rebalancing",
    "goal_planning": "saving goals, retirement, house or car purchase planning, target dates, required monthly savings and which goals can be funded",
    "risk_analysis": (
        "financial risk exposure, emergency fund, concentration, debt and liquidity risk, and stress tests "
        "(stronger foreign currency, falling gold or real estate prices, losing salary)"
    ),
    "spending_intelligence": "spending habits, category trends, overspending, discretionary costs, ways to cut expenses",
    "opportunity_detection": "idle cash, better savings yield, certificate opportunities, ways to earn more on money",
    "performance": "historical investment performance, gains and losses, returns over time",
    "what_if_simulator": (
        "what if simulation, hypothetical changes such as a salary raise or cut, expense increase or "
        "decrease, saving an extra amount each month, reaching a financial goal earlier, a one-time "
        "bonus or windfall, and comparing multiple hypothetical scenarios"
    ),
    "scenario_planner": (
        "life event scenarios such as buying a house or car, losing a job, starting a business, marriage, "
        "an inheritance or retirement, and comparing their effect on net worth"
    ),
    "commitments_calendar": "upcoming bills, renewals and due dates, commitments calendar, what must be paid soon",
}


def semantic_advisor_matches(query: str, available: list[str]) -> list[str]:
    # Lazy imports: importing the providers/retrieval packages at module load pulls
    # core.services in a different order and creates an auth-services import cycle.
    from ai.services.providers.registry.scoring_semantic import select_semantic_matches
    from ai.services.retrieval import semantic_scores

    candidates = {_PREFIX + k: ADVISOR_SERVICE_DESCRIPTIONS[k] for k in available if k in ADVISOR_SERVICE_DESCRIPTIONS}
    if not (query or "").strip() or not candidates:
        return []
    try:
        scores = semantic_scores(query, candidates)
    except Exception as exc:
        logger.info("Semantic advisor matching skipped: %s", exc)
        return []
    if not scores:
        return []
    picked = select_semantic_matches(scores)
    ranked = sorted(picked, key=lambda k: picked[k], reverse=True)[:MAX_SEMANTIC_ADVISORS]
    return [k[len(_PREFIX):] for k in ranked]
