"""
Centralized Financial Advisor Service Registry.

Provides a unified interface for fetching advisor payloads by service key
without coupling consumer components (e.g., ContextBuilder) directly to concrete service classes.
"""

from __future__ import annotations

import copy
import datetime
import logging
from contextlib import contextmanager
from contextvars import ContextVar
from typing import Any, Callable, Iterator

logger = logging.getLogger(__name__)

from core.services.financial_advisor import advisor_config
from core.services.financial_advisor.cash_flow_forecast_service import CashFlowForecastService
from core.services.financial_advisor.commitments_calendar_service import CommitmentsCalendarService
from core.services.financial_advisor.goal_planning_service import GoalPlanningService
from core.services.financial_advisor.opportunity_detection_service import OpportunityDetectionService
from core.services.financial_advisor.overview_service import OverviewService
from core.services.financial_advisor.performance_service import PerformanceService
from core.services.financial_advisor.portfolio_optimizer_service import PortfolioOptimizerService
from core.services.financial_advisor.risk_analysis_service import RiskAnalysisService
from core.services.financial_advisor.scenario_planner_service import ScenarioPlannerService
from core.services.financial_advisor.spending_intelligence_service import SpendingIntelligenceService
from core.services.financial_advisor.wealth_growth_forecast_service import WealthGrowthForecastService
from core.services.financial_advisor.what_if_simulator_service import WhatIfSimulatorService


# Per-request memoization: while one AI answer is being built, the same advisor payload is computed once and the
# same NetWorthService is shared by every advisor service. Outside this block nothing is cached (always fresh).
_request_cache: ContextVar[dict | None] = ContextVar("advisor_request_cache", default=None)


@contextmanager
def advisor_request_cache() -> Iterator[None]:
    if _request_cache.get() is not None:  # already inside one answer: share its cache instead of starting a second one
        yield
        return
    token = _request_cache.set({})
    try:
        yield
    finally:
        _request_cache.reset(token)


def _shared_net_worth_service(cache: dict, owner):
    from core.services.balance.net_worth_service import NetWorthService

    return cache.setdefault(("net_worth_service", owner.pk), NetWorthService(owner))


def _shared(owner) -> dict:
    cache = _request_cache.get()
    if cache is None or owner is None:
        return {}
    return {"net_worth_service": _shared_net_worth_service(cache, owner)}


def _fetch_overview_payload(owner, today: datetime.date | None = None) -> dict[str, Any]:
    return OverviewService(owner, today=today, **_shared(owner)).payload()


def _fetch_cash_flow_payload(owner, today: datetime.date | None = None) -> dict[str, Any]:
    return CashFlowForecastService(owner, today=today).payload()


def _fetch_wealth_growth_payload(owner, today: datetime.date | None = None) -> dict[str, Any]:
    return WealthGrowthForecastService(owner, today=today).payload()


def _fetch_portfolio_optimizer_payload(owner, today: datetime.date | None = None) -> dict[str, Any]:
    return PortfolioOptimizerService(owner, today=today, **_shared(owner)).payload()


def _fetch_goal_planning_payload(owner, today: datetime.date | None = None) -> dict[str, Any]:
    return GoalPlanningService(owner, today=today, **_shared(owner)).payload()


def _fetch_risk_analysis_payload(owner, today: datetime.date | None = None) -> dict[str, Any]:
    return RiskAnalysisService(owner, today=today, **_shared(owner)).payload()


def _fetch_spending_intelligence_payload(owner, today: datetime.date | None = None) -> dict[str, Any]:
    return SpendingIntelligenceService(owner, today=today).payload()


def _fetch_opportunity_detection_payload(owner, today: datetime.date | None = None) -> dict[str, Any]:
    return OpportunityDetectionService(owner, today=today, **_shared(owner)).payload()


def _fetch_performance_payload(owner, today: datetime.date | None = None) -> dict[str, Any]:
    return PerformanceService(owner, today=today, **_shared(owner)).payload()


def _fetch_what_if_simulator_payload(owner, today: datetime.date | None = None) -> dict[str, Any]:
    return WhatIfSimulatorService(owner, today=today).payload()


def _fetch_scenario_planner_payload(owner, today: datetime.date | None = None) -> dict[str, Any]:
    return ScenarioPlannerService(owner, today=today).payload()


def _fetch_commitments_calendar_payload(owner, today: datetime.date | None = None) -> dict[str, Any]:
    today = today or datetime.date.today()
    window = advisor_config.get_int("AI_COMMITMENTS_WINDOW_DAYS")
    return CommitmentsCalendarService(owner, today=today).payload(today, today + datetime.timedelta(days=window))


ADVISOR_SERVICE_PROVIDERS: dict[str, Callable[..., dict[str, Any]]] = {
    "overview": _fetch_overview_payload,
    "cash_flow": _fetch_cash_flow_payload,
    "wealth_growth": _fetch_wealth_growth_payload,
    "portfolio_optimizer": _fetch_portfolio_optimizer_payload,
    "goal_planning": _fetch_goal_planning_payload,
    "risk_analysis": _fetch_risk_analysis_payload,
    "spending_intelligence": _fetch_spending_intelligence_payload,
    "opportunity_detection": _fetch_opportunity_detection_payload,
    "performance": _fetch_performance_payload,
    "what_if_simulator": _fetch_what_if_simulator_payload,
    "scenario_planner": _fetch_scenario_planner_payload,
    "commitments_calendar": _fetch_commitments_calendar_payload,
}


def get_financial_advisor_payload(service_key: str, owner, today: datetime.date | None = None) -> dict[str, Any]:
    """
    Retrieve payload dict for a given service key, scoped to `owner`.
    Returns empty dict if service key is unknown.
    """
    key = str(service_key or "").strip().lower()
    provider = ADVISOR_SERVICE_PROVIDERS.get(key)
    if not provider:
        return {}
    cache = _request_cache.get()
    cache_key = (key, getattr(owner, "pk", None), today)
    if cache is not None and cache_key in cache:
        return copy.deepcopy(cache[cache_key])
    try:
        payload = provider(owner, today)
        if cache is not None:
            cache[cache_key] = copy.deepcopy(payload)
        return payload
    except Exception as exc:
        logger.warning(
            "Failed to retrieve payload for financial advisor service '%s': %s",
            key,
            exc,
            exc_info=True,
        )
        return {}


def get_available_advisor_services() -> list[str]:
    """Return list of supported service keys."""
    return list(ADVISOR_SERVICE_PROVIDERS.keys())
