from __future__ import annotations

from datetime import date, timedelta
from typing import Any, Dict, List

from core.models import GoldPriceHistory
from core.services.balance.net_worth_service import NetWorthService
from core.services.exchange_rate_history_service import ExchangeRateHistoryService
from core.services.financial_advisor import advisor_config
from core.services.financial_advisor.performance_gold_market import (
    GoldMarketView,
    gold_market_payload,
)
from core.services.financial_advisor.performance_series import (
    calendar_moving_average,
    period_impact,
    trend_pct,
)
from core.services.shared.base_currency import (
    GOLD_PRICE_CURRENCY,
    base_rates,
    get_user_base_code,
)
from core.utils import format_date


class PerformanceService:
    def __init__(
        self,
        owner,
        today: date | None = None,
        net_worth_service: NetWorthService | None = None,
        exchange_rate_history_service: ExchangeRateHistoryService | None = None,
    ):
        self.owner = owner
        self.today = today or date.today()
        self._net_worth_service = net_worth_service or NetWorthService(owner)
        self._exchange_rate_history_service = (
            exchange_rate_history_service or ExchangeRateHistoryService()
        )

    @staticmethod
    def _currency_tabs(
        live_rates: Dict[str, Any], base_code: str, gulf: bool
    ) -> List[str]:
        """The user's own active currencies (base excluded; Gulf users never see the Egyptian pound),
        ordered by value per unit relative to the base (highest first), then by code."""
        active = [
            c
            for c in live_rates
            if c != base_code and not (gulf and c == GOLD_PRICE_CURRENCY)
        ]
        ranked = sorted(
            active, key=lambda c: (-float(live_rates.get(c, 0.0) or 0.0), c)
        )
        return ranked[: advisor_config.get_int("PERFORMANCE_CURRENCY_COUNT")]

    def payload(self) -> Dict[str, Any]:

        history_days = advisor_config.get_int("PERFORMANCE_HISTORY_DAYS")
        short_days = advisor_config.get_int("PERFORMANCE_MA_SHORT_DAYS")
        long_days = advisor_config.get_int("PERFORMANCE_MA_LONG_DAYS")
        trend_days = advisor_config.get("PERFORMANCE_TREND_DAYS")
        gold_value = float(
            self._net_worth_service.advisor_components().get("gold_value_base", 0.0)
            or 0.0
        )

        # Bounded gold history in the viewer's market currency; one karat basis for chart and summary.
        gold_history_qs = list(
            GoldPriceHistory.objects.filter(
                timestamp__date__gte=self.today - timedelta(days=history_days)
            ).order_by("timestamp", "id")
        )
        gold_latest = gold_history_qs[-1] if gold_history_qs else None
        gold_view = GoldMarketView(self.owner)
        current_gold_price_24k = (
            gold_view.price(gold_latest, "24k") if gold_latest else 0.0
        )
        latest_update_date = gold_latest.timestamp.date() if gold_latest else self.today
        latest_update_formatted = format_date(latest_update_date)

        gold_dates = [item.timestamp.date() for item in gold_history_qs]
        gold_24k_values = [gold_view.price(item, "24k") for item in gold_history_qs]
        gold_rolling_ma_short = calendar_moving_average(
            gold_dates, gold_24k_values, short_days
        )
        gold_rolling_ma_long = calendar_moving_average(
            gold_dates, gold_24k_values, long_days
        )
        gold_ma_short_summary = next(
            (v for v in reversed(gold_rolling_ma_short) if v is not None), None
        )
        gold_ma_long_summary = next(
            (v for v in reversed(gold_rolling_ma_long) if v is not None), None
        )
        gold_trends = {
            days: trend_pct(gold_dates, gold_24k_values, days, self.today)
            for days in trend_days
        }

        gold_timeseries: List[Dict[str, Any]] = []
        for idx, item in enumerate(gold_history_qs):
            gold_timeseries.append(
                {
                    "timestamp": item.timestamp.isoformat(),
                    "date": format_date(item.timestamp.date()),
                    "carat_24k": round(gold_24k_values[idx], 2),
                    "carat_21k": round(gold_view.price(item, "21k"), 2),
                    "carat_18k": round(gold_view.price(item, "18k"), 2),
                    "ma_short": gold_rolling_ma_short[idx],
                    "ma_long": gold_rolling_ma_long[idx],
                }
            )

        # Historical rates are archived against the platform rate pivot, so
        # they are re-expressed in the viewer's own default currency here
        # (see ExchangeRateHistoryService.get_rate_series_in_base). The base
        # itself would be a flat line of 1, so it is never offered as a tab.
        base_code = get_user_base_code(self.owner)
        live_rates = base_rates(self.owner)
        # The user's own active currencies (never a hardcoded list), base excluded.
        currencies = self._currency_tabs(live_rates, base_code, gold_view.gulf)
        start_date = self.today - timedelta(days=history_days)
        rate_history_available = False
        currencies_data: Dict[str, Dict[str, Any]] = {}

        for code in currencies:
            current_rate = float(live_rates.get(code, 0.0) or 0.0)
            history_rows, skipped_days = (
                self._exchange_rate_history_service.get_rate_series_in_base(
                    currency_code=code,
                    base_code=base_code,
                    start=start_date,
                    end=self.today,
                )
            )

            if history_rows:
                rate_history_available = True

            curr_dates = [r.snapshot_date for r in history_rows]
            curr_values = [float(r.mid_rate) for r in history_rows]
            curr_rolling_ma_short = calendar_moving_average(
                curr_dates, curr_values, short_days, decimals=4
            )
            curr_rolling_ma_long = calendar_moving_average(
                curr_dates, curr_values, long_days, decimals=4
            )

            timeseries: List[Dict[str, Any]] = []
            for idx, row in enumerate(history_rows):
                timeseries.append(
                    {
                        "snapshot_date": row.snapshot_date.isoformat(),
                        "date": format_date(row.snapshot_date),
                        "mid_rate": float(row.mid_rate),
                        "ma_short": curr_rolling_ma_short[idx],
                        "ma_long": curr_rolling_ma_long[idx],
                    }
                )

            latest_hist_rate = float(history_rows[-1].mid_rate) if history_rows else 0.0
            rate_to_use = latest_hist_rate if latest_hist_rate > 0 else current_rate
            trends = {
                days: trend_pct(curr_dates, curr_values, days, self.today)
                for days in trend_days
            }
            ma_short_summary = next(
                (v for v in reversed(curr_rolling_ma_short) if v is not None), None
            )
            ma_long_summary = next(
                (v for v in reversed(curr_rolling_ma_long) if v is not None), None
            )

            currencies_data[code] = {
                "currency_code": code,
                "current_rate": round(rate_to_use, 4),
                "skipped_days": skipped_days,
                **{f"trend_{days}d": trends[days] for days in trend_days},
                "ma_short": ma_short_summary,
                "ma_long": ma_long_summary,
                "timeseries": timeseries,
            }

        return {
            "as_of": self.today.isoformat(),
            "gold": {
                **gold_market_payload(gold_view),
                "current_price_24k": round(current_gold_price_24k, 2),
                "latest_update": latest_update_formatted,
                **{f"trend_{days}d": gold_trends[days] for days in trend_days},
                "ma_short": gold_ma_short_summary,
                "ma_long": gold_ma_long_summary,
                "timeseries": gold_timeseries,
                "exposure": {
                    "gold_value": round(gold_value, 2),
                    **{
                        f"impact_{days}d": period_impact(gold_value, gold_trends[days])
                        for days in trend_days
                    },
                },
            },
            "currencies": {
                "rate_history_available": rate_history_available,
                "base_code": base_code,
                "codes": currencies,
                "data": currencies_data,
            },
        }
