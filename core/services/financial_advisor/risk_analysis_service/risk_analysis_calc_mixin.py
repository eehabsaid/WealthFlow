"""
NOTE: Part of the risk_analysis_service package (split per the >200-line rule).
RiskCalcMixin holds the six per-category risk score calculators. Each returns
(score, reason_key, reason_params). Every threshold, weight and curve comes from
advisor_config; scores move continuously (no cliffs) as the inputs change.
"""
from __future__ import annotations

from typing import TYPE_CHECKING, List, Tuple

from core.services.financial_advisor import advisor_config
from core.services.financial_advisor.risk_analysis_service.metrics import _to_float
from core.services.financial_advisor.shared import concentration_score, piecewise

if TYPE_CHECKING:
    from core.services.financial_advisor.goal_planning_service import GoalPlanningService
    from core.services.financial_advisor.portfolio_optimizer_service import PortfolioOptimizerService


class RiskCalcMixin:
    # Contract provided by the composed RiskAnalysisService (risk_analysis_core.py);
    # declared for type checkers only (no runtime effect).
    if TYPE_CHECKING:
        _goal_service: GoalPlanningService
        _monthly_expenses_override: float | None
        _optimizer_service: PortfolioOptimizerService
    def _calc_liquidity_risk(self, comp: dict) -> Tuple[float, str, dict]:
        if self._monthly_expenses_override is not None:
            monthly_expenses = max(0.0, self._monthly_expenses_override)
        else:
            monthly_expenses = self._optimizer_service._monthly_expense_average()
        if monthly_expenses <= 0:
            # No recorded expenses: coverage can't be measured, so stay neutral.
            return advisor_config.get_float("RISK_NO_EXPENSE_SCORE"), "risk_analysis_reason_liq_no_data", {}
        cash_val = _to_float(comp.get("allocation_values", {}).get("type_cash"))
        cert_val = _to_float(comp.get("allocation_values", {}).get("bank_certificates"))
        months = self._optimizer_service._emergency_fund_months(cash_val + cert_val, monthly_expenses) or 0.0
        score = piecewise(months, advisor_config.get_points("RISK_LIQUIDITY_POINTS"))
        params = {"months": str(round(months, 1))}
        if months >= advisor_config.get_int("EMERGENCY_FUND_TARGET_MONTHS"):
            return score, "risk_analysis_reason_liq_good", params
        if months >= advisor_config.get_float("RISK_LIQUIDITY_HIGH_MONTHS"):
            return score, "risk_analysis_reason_liq_mod", params
        return score, "risk_analysis_reason_liq_high", params

    def _concentration(self, kind: str, pct: float) -> Tuple[float, str, dict]:
        threshold = advisor_config.get_dict("RISK_CONCENTRATION_THRESHOLDS")[kind]
        high_pct = advisor_config.get_dict("RISK_CONCENTRATION_HIGH_PCT")[kind]
        score = concentration_score(pct, threshold, advisor_config.get_dict("RISK_GOOD_SCORES")[kind])
        if pct <= threshold:
            return score, f"risk_analysis_reason_{self._REASON_PREFIX[kind]}_good", {}
        level = "high" if pct > high_pct else "mod"
        return score, f"risk_analysis_reason_{self._REASON_PREFIX[kind]}_{level}", {"pct": str(round(pct * 100))}

    _REASON_PREFIX = {"bank": "bank", "asset": "asset", "currency": "curr"}

    def _empty(self, kind: str) -> Tuple[float, str, dict]:
        return advisor_config.get_float("RISK_EMPTY_SCORE"), f"risk_analysis_reason_{self._REASON_PREFIX[kind]}_none", {}

    def _calc_bank_concentration_risk(self, comp: dict) -> Tuple[float, str, dict]:
        bank_exposure = self._optimizer_service._bank_exposure(comp)
        total = sum(b["value"] for b in bank_exposure)
        if not bank_exposure or total <= 0:
            return self._empty("bank")
        return self._concentration("bank", bank_exposure[0]["value"] / total)

    def _calc_fixed_asset_concentration_risk(self, comp: dict) -> Tuple[float, str, dict]:
        alloc_vals = comp.get("allocation_values", {})
        assets = [_to_float(alloc_vals.get(k)) for k in ("type_real_estate", "type_gold", "type_vehicles", "type_other_assets")]
        total = sum(assets)
        if total <= 0:
            return self._empty("asset")
        return self._concentration("asset", max(assets) / total)

    def _calc_currency_exposure_risk(self, comp: dict) -> Tuple[float, str, dict]:
        currency_exposure = self._optimizer_service._currency_exposure(comp)
        total = sum(c["value"] for c in currency_exposure)
        if not currency_exposure or total <= 0:
            return self._empty("currency")
        return self._concentration("currency", currency_exposure[0]["value"] / total)

    def _calc_income_stability_risk(self, income_sources: List[dict]) -> Tuple[float, str, dict]:
        total_income = sum(s["value"] for s in income_sources)
        if total_income <= 0:
            return advisor_config.get_float("RISK_NO_INCOME_SCORE"), "risk_analysis_reason_inc_none", {}

        salary_source = next((s for s in income_sources if s["id"] == "salary"), None)
        salary_val = salary_source["value"] if salary_source else 0.0
        non_salary_pct = ((total_income - salary_val) / total_income) * 100.0
        points = advisor_config.get_points("RISK_INCOME_POINTS")
        score = piecewise(non_salary_pct, points)

        if len(income_sources) < 2:
            return score, "risk_analysis_reason_inc_high", {}
        if non_salary_pct >= points[-1][0]:
            return score, "risk_analysis_reason_inc_good", {}
        return score, "risk_analysis_reason_inc_mod", {}

    def _calc_goal_completion_risk(self) -> Tuple[float, str, dict]:
        summary = self._goal_service.payload().get("summary", {})
        total_goals = summary.get("total_goals", 0)
        overall_progress = summary.get("overall_progress_pct", 0.0)
        if total_goals == 0:
            return advisor_config.get_dict("RISK_GOOD_SCORES")["goal"], "risk_analysis_reason_goal_none", {}

        progress_weight = advisor_config.get_float("RISK_GOAL_PROGRESS_WEIGHT")
        at_risk_pct = (summary.get("at_risk_goals", 0) / total_goals) * 100.0
        risk = min(100.0, (100.0 - overall_progress) * progress_weight + at_risk_pct * (1.0 - progress_weight))

        if risk <= advisor_config.get_float("RISK_LEVEL_LOW_MAX"):
            reason = "risk_analysis_reason_goal_good"
        elif risk <= advisor_config.get_float("RISK_LEVEL_MODERATE_MAX"):
            reason = "risk_analysis_reason_goal_mod"
        else:
            reason = "risk_analysis_reason_goal_high"
        return risk, reason, {"pct": str(round(overall_progress))}
