"""
Constants for AI Context Builder Service — advisor service selection.
"""

from __future__ import annotations

DEFAULT_CORE_SERVICES = ["overview", "cash_flow", "goal_planning", "risk_analysis"]

TOPIC_KEYWORD_MAP: dict[str, list[str]] = {
    "portfolio_optimizer": ["portfolio", "allocation", "rebalance", "diversification", "asset class"],
    "wealth_growth": ["growth", "future wealth", "long term", "projection", "forecast", "compounding"],
    "spending_intelligence": ["spending", "expense", "category", "budget", "trend", "cost", "discretionary"],
    "opportunity_detection": ["opportunity", "idle cash", "yield", "optimize", "savings"],
    "performance": ["performance", "returns", "historical", "gain", "loss", "metric"],
    "risk_analysis": [
        "risk", "stress test", "emergency fund", "liquidity", "concentration",
        "مخاطر", "اختبار الضغط", "صندوق الطوارئ", "risque", "test de résistance", "fonds d'urgence",
        "risiko", "stresstest", "notfallfonds",
    ],
    "goal_planning": [
        "goal", "goals", "retirement", "target date", "down payment", "saving target",
        "هدف", "أهداف", "تقاعد", "objectif", "objectifs", "retraite", "ziel", "ziele", "ruhestand",
    ],
    "commitments_calendar": [
        "bill", "bills", "renewal", "renewals", "due", "calendar", "commitment", "commitments", "upcoming payments",
        "فاتورة", "فواتير", "تجديد", "استحقاق", "تقويم", "التزامات",
        "facture", "factures", "renouvellement", "échéance", "calendrier", "engagements",
        "rechnung", "rechnungen", "verlängerung", "fällig", "kalender", "verpflichtungen",
    ],
    "what_if_simulator": [
        "what if", "simulate", "simulation", "salary increase", "windfall",
        "if my salary", "if my expenses", "if i save", "extra savings", "save more",
        "reach my goal", "how much earlier", "one-time bonus",
        "لو زادت", "لو خفضت", "لو ادخرت", "إذا زادت", "إذا خفضت",
        "si mon salaire", "si mes dépenses", "si j'épargne", "épargne en plus",
        "wenn mein gehalt", "wenn meine ausgaben", "wenn ich mehr spare", "zusätzlich spare",
    ],
    "scenario_planner": [
        "scenario", "life event", "buy a house", "buy a car", "job loss", "lose my job", "start a business",
        "marriage", "inheritance", "سيناريو", "حدث", "scénario", "événement de vie", "szenario", "lebensereignis",
    ],
}


def match_advisor_services_by_name(query_lower: str, available_services: list[str]) -> list[str]:
    """Whole-word match of advisor service names (e.g. "what_if_simulator" ->
    "what", "if", "simulator") against the query. Skips words <=3 chars (e.g.
    "what", "if", "is") — common English words, not distinctive service-name
    terms. A naive substring check here previously let "what" false-match
    what_if_simulator on almost any question phrased as "what is...", pulling
    in that service's full payload as pure noise."""
    import re

    matched: list[str] = []
    for service_key in available_services:
        clean_key = service_key.replace("_", " ").lower()
        terms = [t for t in clean_key.split() if len(t) > 3]
        if terms and any(re.search(rf"\b{re.escape(t)}\b", query_lower) for t in terms):
            matched.append(service_key)
    return matched
