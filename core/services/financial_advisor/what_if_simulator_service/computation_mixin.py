from __future__ import annotations

from datetime import date
from typing import TYPE_CHECKING, Any, Dict, List, Optional

from core.services.financial_advisor.goal_planning_service import GoalPlanningService
from core.services.financial_advisor.portfolio_optimizer_service import (
    PortfolioOptimizerService,
)
from core.services.financial_advisor.risk_analysis_service import RiskAnalysisService
from core.services.financial_advisor.shared.coverage import coverage_months
from core.services.financial_advisor.what_if_simulator_service.helpers import _to_float

if TYPE_CHECKING:
    from django.contrib.auth.models import User

    from core.services.balance.net_worth_service import NetWorthService
    from core.services.financial_advisor.wealth_growth_forecast_service import (
        WealthGrowthForecastService,
    )


class ComputationMixin:
    """Engine calls: current values, net-worth series, risk score, cash coverage."""

    # Contract provided by the composed WhatIfSimulatorService (__init__.py);
    # declared for type checkers only (no runtime effect).
    if TYPE_CHECKING:
        owner: User
        today: date
        GOLD_SLIDER_MAX_MULTIPLIER: float
        REINVESTMENT_OPTIONS: List[str]
        _net_worth_service: NetWorthService
        _forecast_service: WealthGrowthForecastService

    def _current_values(self) -> Dict[str, Any]:
        """Fetch real current portfolio values.  Called once per payload() call."""
        cert_forecast = self._net_worth_service.certificate_forecast_payload(
            today=self.today
        )
        comp = self._net_worth_service.advisor_components()

        monthly_salary = _to_float(cert_forecast.get("monthly_salary"))
        avg_monthly_expenses = _to_float(cert_forecast.get("avg_monthly_expenses"))
        cash_balance = _to_float(cert_forecast.get("cash_balance"))

        total_net_worth = _to_float(comp.get("net_worth_base"))
        gold_value = _to_float(comp.get("gold_value_base"))
        gold_pct = (
            (gold_value / total_net_worth * 100.0) if total_net_worth > 0 else 0.0
        )

        gold_band = PortfolioOptimizerService.RECOMMENDED_BANDS.get("gold")
        gold_band_min = gold_band.min_pct if gold_band else 10.0
        gold_band_max = gold_band.max_pct if gold_band else 20.0
        gold_slider_max = gold_band_max * self.GOLD_SLIDER_MAX_MULTIPLIER

        return {
            "monthly_salary": round(monthly_salary, 2),
            "salary_slider_enabled": monthly_salary > 0,
            "monthly_expenses": round(avg_monthly_expenses, 2),
            "cash_balance": round(cash_balance, 2),
            "liquid_base": round(
                _to_float(comp.get("liquid_cash_certificates_base")), 2
            ),
            "gold_value": round(gold_value, 2),
            "total_net_worth": round(total_net_worth, 2),
            "gold_allocation_pct": round(gold_pct, 2),
            "gold_band_min": gold_band_min,
            "gold_band_max": gold_band_max,
            "gold_allocation_max_slider": gold_slider_max,
            "reinvestment_options": list(self.REINVESTMENT_OPTIONS),
        }

    def _compute_net_worth_series(
        self, scenario_overrides: dict | None
    ) -> Dict[str, Any]:
        """Return the expected-scenario 12-month series via forecast_with_overrides().
        When scenario_overrides is None or empty, output is identical to _build_series().
        """
        series = self._forecast_service.forecast_with_overrides(
            "expected", scenario_overrides
        )
        return series

    def _compute_risk_score(
        self,
        salary_override: Optional[float],
        monthly_expenses_override: Optional[float],
        goal_capacity_override: Optional[float] = None,
    ) -> float:
        """Run the full RiskAnalysisService pipeline with the overridden inputs (income, spending, goal capacity)."""
        svc = RiskAnalysisService(
            self.owner,
            today=self.today,
            net_worth_service=self._net_worth_service,
            salary_override=salary_override,
            monthly_expenses_override=monthly_expenses_override,
            goal_capacity_override=goal_capacity_override,
        )
        return _to_float(svc.payload().get("risk_score", {}).get("score"))

    def _baseline_goal_capacity(self) -> float:
        return GoalPlanningService(
            self.owner, today=self.today, net_worth_service=self._net_worth_service
        )._monthly_capacity_base()

    @staticmethod
    def _liquid_coverage_months(
        point: Optional[Dict[str, Any]],
        base_point: Optional[Dict[str, Any]],
        current_liquid: float,
        monthly_expenses: float,
    ) -> Optional[float]:
        """Coverage months of today's liquid money moved by the scenario's projected liquid change.

        Liquid = cash + banks + certificates, no gold (the shared definition). With point == base_point the change
        is zero, so the baseline equals the number every other tab shows.
        """
        if not point or not base_point:
            return None

        def liquid_of(p: Dict[str, Any]) -> float:
            return _to_float(p.get("liquid_cash")) + _to_float(p.get("certificates"))

        shifted = current_liquid + liquid_of(point) - liquid_of(base_point)
        return coverage_months(shifted, monthly_expenses)
