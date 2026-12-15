from __future__ import annotations

from datetime import date
from typing import TYPE_CHECKING, Any, Callable, Dict, List

from core.models import BankCertificate, FixedAsset

from .utils import _to_float

if TYPE_CHECKING:
    from django.contrib.auth.models import User

    from core.services.balance.net_worth_service import NetWorthService
    from core.services.financial_advisor.cash_flow_forecast_service import CashFlowForecastService


class PortfolioDataMixin:
    """Gathers current portfolio state used as the baseline for forecasts."""

    # Contract provided by the composed WealthGrowthForecastService (service.py) and
    # its sibling mixins; declared for type checkers only (no runtime effect).
    if TYPE_CHECKING:
        owner: User
        today: date
        _net_worth_service: NetWorthService
        _cash_flow_service: CashFlowForecastService
        _certificate_rows: Callable[[], List[Dict[str, Any]]]

    def _portfolio(self) -> Dict[str, Any]:
        comp = self._net_worth_service.advisor_components()
        forecast = self._net_worth_service.certificate_forecast_payload(today=self.today)
        cash_payload = self._cash_flow_service.payload()
        return {
            "current_net_worth": _to_float(comp["net_worth_base"]),
            "current_cash": _to_float(cash_payload["checkpoints"]["current"]),
            "bank_balances": _to_float(comp["banks_total_base"]),
            "fixed_assets": _to_float(comp["fixed_assets_total_base"]),
            "gold_value": _to_float(comp["gold_value_base"]),
            "certificate_value": _to_float(comp["certificate_total_base"]),
            "certificate_interest_monthly": _to_float(comp["certificate_interest_total_base"]),
            "cash_checkpoints": cash_payload["checkpoints"],
            "cash_timeline": cash_payload["timeline"],
            "gold_trend_30": _to_float(forecast["gold_trend_30"]),
            "gold_trend_90": _to_float(forecast["gold_trend_90"]),
            "gold_ma_gap_pct": _to_float(forecast["gold_ma_gap_pct"]),
            "gold_signal": _to_float(forecast["gold_signal"]),
            "monthly_rental_income": _to_float(forecast["monthly_rental_income"]),
            "monthly_salary": _to_float(forecast["monthly_salary"]),
            "monthly_certificate_income": _to_float(forecast["monthly_certificate_income"]),
            "total_monthly_income": _to_float(forecast["total_monthly_income"]),
            "monthly_expenses": _to_float(forecast.get("avg_monthly_expenses", 0.0)),
            "certificate_rows": self._certificate_rows(),
            "asset_sales": self._planned_asset_sales(),
        }

    def _planned_asset_sales(self) -> list:
        """Planned sales inside the horizon: the asset leaves the portfolio on the sale date (the proceeds are cash)."""
        sales = self._cash_flow_service._asset_sale_events()
        values = {
            asset.id: _to_float(asset.current_market_value)
            for asset in FixedAsset.objects.filter(owner=self.owner, id__in=[e.meta["asset_id"] for e in sales])
        }
        return [{"date": e.event_date, "value": values.get(int(e.meta["asset_id"]), 0.0)} for e in sales]

    def _get_active_certs(self):
        if not hasattr(self, "_cached_certs"):
            self._cached_certs = list(BankCertificate.objects.select_related("currency").filter(owner=self.owner))
        return self._cached_certs

    def _convert_rate(self, currency_code: str) -> float:
        from core.services.shared.base_currency import get_user_base_code

        rates = self._net_worth_service.advisor_components()["rates"]
        code = str(currency_code or "").upper() or get_user_base_code(self.owner)
        return _to_float(rates.get(code)) or 0.0
