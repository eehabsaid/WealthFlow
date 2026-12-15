"""Phase 1 of payload(): allocation, health score, and exposure computation.

NOTE (200-line file convention): part of the split of
core/services/financial_advisor/portfolio_optimizer_service.py (659 lines).
Builds a typed PortfolioContext dataclass carrier consumed by payload.py
(mirrors the BaselineContext/ForecastContext dataclass-carrier pattern used
in scenario_planner_service/ and net_worth_service/).
"""
from __future__ import annotations

from dataclasses import dataclass, field
from datetime import date
from typing import TYPE_CHECKING, Callable, Dict, List

from core.services.financial_advisor import advisor_config
from core.services.financial_advisor.shared import concentration_report, get_expense_baseline

from .shared import _to_float

if TYPE_CHECKING:
    from core.services.balance.net_worth_service import NetWorthService
    from django.contrib.auth.models import User

    from .shared import AllocationBand


@dataclass
class PortfolioContext:
    comp: dict
    total_portfolio: float
    allocation_values: Dict[str, float]
    allocation_percentages: Dict[str, float]
    monthly_expenses: float
    emergency_months: float | None
    health_score: float
    metrics: Dict[str, float]
    allocation_cards: List[dict]
    categories_owned: int
    bank_exposure: List[dict]
    currency_exposure: List[dict]
    top_assets: List[dict]
    largest_balance: dict
    largest_category_key: str
    largest_category_pct: float
    largest_category_label: str
    diversification_rating_key: str
    largest_bank: dict = field(default_factory=dict)
    largest_currency: dict = field(default_factory=dict)
    largest_asset: dict = field(default_factory=dict)
    highest_appreciating_asset: dict = field(default_factory=dict)
    liquid_for_emergency: float = 0.0   # cash + certificates (gold excluded): the numerator of emergency_months
    baseline_months: int = 0            # full calendar months averaged into monthly_expenses
    baseline_basis: str = "none"        # full_months | prorated_current | none
    concentration: dict = field(default_factory=dict)  # shared concentration engine report
    gross_assets: float = 0.0
    liabilities_total: float = 0.0
    net_worth: float = 0.0


class PayloadMetricsMixin:
    # Contract provided by the composed PortfolioOptimizerService (__init__.py)
    # and sibling mixins; declared for type checkers only (no runtime effect).
    if TYPE_CHECKING:
        owner: "User"
        today: date
        net_worth: "NetWorthService"
        ALLOCATION_LABELS: Dict[str, str]
        RECOMMENDED_BANDS: Dict[str, "AllocationBand"]
        _allocation_values: Callable[[dict], Dict[str, float]]
        _allocation_percentages: Callable[[Dict[str, float], float], Dict[str, float]]
        _allocation_cards: Callable[[Dict[str, float], Dict[str, float]], List[dict]]
        _monthly_expense_average: Callable[[], float]
        _latest_monthly_income: Callable[[], float]
        _emergency_fund_months: Callable[[float, float], float | None]
        _score_range_metric: Callable[[float, float, float], float]
        _score_emergency_fund: Callable[[float | None], float]
        _score_diversification: Callable[[Dict[str, float]], float]
        _diversification_rating: Callable[..., str]
        _bank_exposure: Callable[[dict], List[dict]]
        _currency_exposure: Callable[[dict], List[dict]]
        _top_assets: Callable[[dict, float], List[dict]]
        _largest_balance_entry: Callable[[dict], dict]
        _highest_appreciating_asset: Callable[[List[dict]], dict]

    def _build_portfolio_context(self) -> PortfolioContext:
        comp = self.net_worth.advisor_components()
        net_worth = _to_float(comp.get("net_worth_base"))
        gross_assets = _to_float(comp.get("gross_assets_base")) or net_worth
        liabilities_total = _to_float(comp.get("liabilities_total_base"))
        allocation_values = self._allocation_values(comp)
        # Percentages use GROSS assets so they always add up to 100%; liabilities are shown separately.
        allocation_percentages = self._allocation_percentages(allocation_values, gross_assets)
        total_portfolio = gross_assets

        monthly_expenses = self._monthly_expense_average()
        liquid_for_emergency = allocation_values["cash"] + allocation_values["certificates"]
        emergency_months = self._emergency_fund_months(liquid_for_emergency, monthly_expenses)
        baseline = get_expense_baseline(self.owner, self.today)
        target_months = advisor_config.get_int("EMERGENCY_FUND_TARGET_MONTHS")

        liquid_pct = _to_float(allocation_percentages.get("cash"))
        ranges = advisor_config.get_dict("PORTFOLIO_HEALTH_RANGES")
        gold_band = self.RECOMMENDED_BANDS["gold"]

        liquidity_metric = self._score_range_metric(liquid_pct, *ranges["liquidity"])
        liq_floor, liq_slope, liq_cap = advisor_config.get_numbers("PORTFOLIO_HIGH_LIQUIDITY_SCORE")
        if liquid_pct > ranges["liquidity"][1] and emergency_months is not None and emergency_months >= target_months:
            liquidity_metric = max(liquidity_metric, liq_floor - min((liquid_pct - ranges["liquidity"][1]) * liq_slope, liq_cap))
        fixed_metric = self._score_range_metric(
            _to_float(allocation_percentages.get("real_estate"))
            + _to_float(allocation_percentages.get("vehicles"))
            + _to_float(allocation_percentages.get("other_assets")),
            *ranges["fixed"],
        )
        gold_metric = self._score_range_metric(_to_float(allocation_percentages.get("gold")), gold_band.min_pct, gold_band.max_pct)
        emergency_metric = self._score_emergency_fund(emergency_months)
        diversification_metric = self._score_diversification(allocation_percentages)

        weights = dict(advisor_config.get_dict("PORTFOLIO_HEALTH_WEIGHTS"))
        scores = {"liquidity": liquidity_metric, "fixed": fixed_metric, "gold": gold_metric,
                  "emergency": emergency_metric, "diversification": diversification_metric}
        if emergency_months is None:  # unmeasurable: leave it out and re-balance the remaining weights
            weights.pop("emergency")
        weighted_score = sum(scores[key] * weight for key, weight in weights.items()) / sum(weights.values())
        monthly_income = self._latest_monthly_income()
        monthly_cash_flow = monthly_income - monthly_expenses
        if monthly_cash_flow > 0:
            bonus_max = advisor_config.get_float("PORTFOLIO_SURPLUS_BONUS_MAX")
            weighted_score += min(bonus_max, (monthly_cash_flow / max(monthly_expenses, 1.0)) * bonus_max)
        health_score = round(max(0.0, min(100.0, weighted_score)), 1)

        allocation_cards = self._allocation_cards(allocation_values, allocation_percentages)

        # Asset classes count only fixed-asset classes (Cash/Banks/Certificates are excluded).
        categories_owned = len(
            [
                value
                for value in [
                    _to_float(allocation_values.get("real_estate")),
                    _to_float(allocation_values.get("vehicles")),
                    _to_float(allocation_values.get("gold")),
                    _to_float(allocation_values.get("other_assets")),
                ]
                if value > 0
            ]
        )
        bank_exposure = self._bank_exposure(comp)
        currency_exposure = self._currency_exposure(comp)
        top_assets = self._top_assets(comp, total_portfolio)
        largest_balance = self._largest_balance_entry(comp)

        largest_category_key = (
            max(allocation_percentages, key=lambda key: allocation_percentages.get(key, 0.0))
            if allocation_percentages
            else "cash"
        )
        largest_category_pct = _to_float(allocation_percentages.get(largest_category_key))
        largest_category_label = self.ALLOCATION_LABELS.get(largest_category_key, "portfolio_optimizer_asset_cash")
        diversification_rating_key = self._diversification_rating(
            asset_classes_owned=categories_owned,
            largest_concentration_pct=largest_category_pct,
            liquid_pct=liquid_pct,
            diversification_metric=diversification_metric,
        )

        concentration = concentration_report(
            allocation_percentages,
            {k: allocation_values[k] for k in ("real_estate", "gold", "vehicles", "other_assets")},
            bank_exposure,
            currency_exposure,
        )
        largest_bank = bank_exposure[0] if bank_exposure else {"bank_name": "-", "value": 0.0}
        largest_currency = currency_exposure[0] if currency_exposure else {"code": "", "value": 0.0}
        largest_asset = top_assets[0] if top_assets else {"asset": "-", "value": 0.0}
        highest_appreciating_asset = self._highest_appreciating_asset(top_assets)

        return PortfolioContext(
            comp=comp,
            total_portfolio=total_portfolio,
            allocation_values=allocation_values,
            allocation_percentages=allocation_percentages,
            monthly_expenses=monthly_expenses,
            emergency_months=emergency_months,
            health_score=health_score,
            metrics={
                "liquidity": round(liquidity_metric, 2),
                "fixed_assets": round(fixed_metric, 2),
                "gold": round(gold_metric, 2),
                "emergency_fund": round(emergency_metric, 2),
                "diversification": round(diversification_metric, 2),
            },
            allocation_cards=allocation_cards,
            categories_owned=categories_owned,
            bank_exposure=bank_exposure,
            currency_exposure=currency_exposure,
            top_assets=top_assets,
            largest_balance=largest_balance,
            largest_category_key=largest_category_key,
            largest_category_pct=largest_category_pct,
            largest_category_label=largest_category_label,
            diversification_rating_key=diversification_rating_key,
            largest_bank=largest_bank,
            largest_currency=largest_currency,
            largest_asset=largest_asset,
            highest_appreciating_asset=highest_appreciating_asset,
            liquid_for_emergency=liquid_for_emergency,
            baseline_months=baseline.months_used,
            baseline_basis=baseline.basis,
            concentration=concentration,
            gross_assets=gross_assets,
            liabilities_total=liabilities_total,
            net_worth=net_worth,
        )
