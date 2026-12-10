"""
Portfolio composition mixin for NetWorthService.

NOTE (200-line file convention): split out of the original monolithic
core/services/balance/net_worth_service.py (1162 lines). See
data_access.py for the mixin this depends on, and helpers.py for shared
utils. __init__.py assembles NetWorthService from all mixins in this
package.
"""
from __future__ import annotations

import calendar
from datetime import date
from typing import Dict

from core.models import BalanceEntry
from core.services.certificate.period_interest import active_certificate_interest

from core.services.balance.net_worth_service.helpers import _normalize_gold_purity, _to_float


class NetWorthPortfolioMixin:
    """portfolio_components, balance_payload, fixed_assets_snapshot."""

    def portfolio_components(self) -> dict:
        def _build():
            rates = self._latest_rates()
            base = self._base_code()
            gold_rate = self._gold_rate()
            entries = self._projected_balance_entries()
            totals_by_currency: Dict[str, float] = {}

            cash_total = 0.0
            banks_total = 0.0
            cash_base_legacy = 0.0
            cert_legacy_base = 0.0
            foreign_value = 0.0
            gold_value = 0.0
            gold_grams = 0.0

            cashback_map = self._gold_cashback_by_key()

            liabilities_total = 0.0
            virtual_rental_income = 0.0

            for item in entries:
                code = str(item.get("currency_code") or "").upper()
                amount = _to_float(item.get("amount"))
                balance_type = str(item.get("balance_type") or "")
                entry_id = str(item.get("id") or "")
                # Projected (virtual) rows are not cash: a mortgage is a liability, rental income is a projection.
                if entry_id.startswith("virtual-mortgage-liability"):
                    liabilities_total += abs(self._converted_base(amount, code, rates))
                    continue
                if entry_id.startswith("virtual-rental-income"):
                    virtual_rental_income += self._converted_base(amount, code, rates)
                    continue
                totals_by_currency[code] = totals_by_currency.get(code, 0.0) + amount

                if balance_type == BalanceEntry.BalanceType.CERTIFICATE:
                    if code == base:
                        cert_legacy_base += amount
                    continue

                if code == "GOLD":
                    purity_key = _normalize_gold_purity(item.get("purity"))
                    sell_price = self._sell_price_per_gram(purity_key)
                    cashback = _to_float(cashback_map.get(purity_key, 0.0))
                    gold_grams += amount
                    gold_value += amount * (sell_price + cashback) * gold_rate
                    continue

                converted = self._converted_base(amount, code, rates)
                if code != base:
                    foreign_value += converted
                else:
                    cash_base_legacy += amount

                if balance_type == BalanceEntry.BalanceType.BANK:
                    banks_total += converted
                else:
                    cash_total += converted

            cert_total_base = 0.0
            cert_interest_total_base = 0.0
            # Certificate income of the CURRENT month: interest actually due this month
            # (issue date + N x frequency), same rule as the Expenses Report income.
            today = date.today()
            month_start = today.replace(day=1)
            month_end = today.replace(day=calendar.monthrange(today.year, today.month)[1])
            for cert in self._active_certificates():
                code = str(getattr(cert.currency, "code", base) or base).upper()
                cert_total_base += self._converted_base(_to_float(cert.amount), code, rates)
                cert_interest_total_base += self._converted_base(active_certificate_interest(cert, month_start, month_end), code, rates)

            fixed_breakdown = self._fixed_assets_breakdown()
            fixed_total = fixed_breakdown["real_estate"] + fixed_breakdown["vehicles"] + fixed_breakdown["other_assets"]
            liquid_total = cash_total + banks_total + cert_total_base + gold_value
            gross_assets = liquid_total + fixed_total
            net_worth = gross_assets - liabilities_total

            allocation_values = {
                "type_cash": cash_total + banks_total,
                "bank_certificates": cert_total_base,
                "type_gold": gold_value,
                "type_real_estate": fixed_breakdown["real_estate"],
                "type_vehicles": fixed_breakdown["vehicles"],
                "type_other_assets": fixed_breakdown["other_assets"],
            }
            allocation_pct = {
                key: round((value / gross_assets) * 100, 2) if gross_assets > 0 else 0.0
                for key, value in allocation_values.items()
            }

            return {
                "entries": entries,
                "totals_by_currency": totals_by_currency,
                "rates": rates,
                "cash_base_legacy": cash_base_legacy - cert_legacy_base,
                "certificate_base_legacy": cert_legacy_base,
                "cash_total_base": cash_total,
                "banks_total_base": banks_total,
                "foreign_currency_base": foreign_value,
                "certificate_total_base": cert_total_base,
                "certificate_interest_total_base": cert_interest_total_base,
                "gold_value_base": gold_value,
                "gold_grams": gold_grams,
                "fixed_assets": fixed_breakdown,
                "fixed_assets_total_base": fixed_total,
                "liquid_assets_total_base": liquid_total,
                "net_worth_base": net_worth,
                "gross_assets_base": gross_assets,
                "liabilities_total_base": liabilities_total,
                "liabilities": self._mortgage_liabilities(),
                "virtual_rental_income_base": virtual_rental_income,
                "allocation_values": allocation_values,
                "allocation_percentages": allocation_pct,
            }

        return self._cached("portfolio_components", _build)

    def _mortgage_liabilities(self) -> list:
        """Mortgages as their own component: remaining balance, end date and monthly installment (assets are in base currency)."""
        from core.models import AssetMortgage

        rows = AssetMortgage.objects.select_related("asset").filter(
            asset__owner=self.owner, asset__status="Owned", remaining_balance__gt=0
        ).order_by("id")
        return [
            {
                "asset_name": m.asset.name,
                "remaining_balance": _to_float(m.remaining_balance),
                "monthly_installment": _to_float(m.monthly_installment),
                "end_date": m.end_date.isoformat() if m.end_date else None,
            }
            for m in rows
        ]

    def balance_payload(self) -> dict:
        comp = self.portfolio_components()
        rates = comp["rates"]
        totals_by_currency = comp["totals_by_currency"]
        liquid_base_cash = self._strict_base_cash_balance()

        usd_amount = _to_float(totals_by_currency.get("USD"))
        eur_amount = _to_float(totals_by_currency.get("EUR"))
        sar_amount = _to_float(totals_by_currency.get("SAR"))

        usd_rate = _to_float(rates.get("USD"))
        eur_rate = _to_float(rates.get("EUR"))
        sar_rate = _to_float(rates.get("SAR"))

        usd_value = usd_amount * usd_rate
        eur_value = eur_amount * eur_rate
        sar_value = sar_amount * sar_rate
        # Balance-only grand total: every currency held, converted into the
        # user's default currency (rates.get is 0 for gold, whose value is added
        # separately), plus the gold value, plus this month's projected rental income
        # (shown as a row on the Balance page; it is NOT cash/liquid, so it stays out of those components).
        balance_only_grand_total = _to_float(comp["gold_value_base"]) + _to_float(comp["virtual_rental_income_base"]) + sum(
            _to_float(amount) * _to_float(rates.get(code))
            for code, amount in totals_by_currency.items()
        )

        return {
            "entries": comp["entries"],
            "summary": {
                "totals_by_currency": totals_by_currency,
                "cash_base": round(comp["cash_base_legacy"], 2),
                "liquid_base_cash": round(liquid_base_cash, 2),
                "certificate_base": round(comp["certificate_base_legacy"], 2),
                "rates_to_base": {code: rates[code] for code in totals_by_currency if code in rates},
                "usd_rate": usd_rate,
                "eur_rate": eur_rate,
                "sar_rate": sar_rate,
                "usd_value": round(usd_value, 2),
                "eur_value": round(eur_value, 2),
                "sar_value": round(sar_value, 2),
                "gold_value": round(comp["gold_value_base"], 2),
                "liquid_total": round(comp["liquid_assets_total_base"], 2),
                "fixed_assets_total": round(comp["fixed_assets_total_base"], 2),
                "real_estate_value": round(comp["fixed_assets"]["real_estate"], 2),
                "vehicles_value": round(comp["fixed_assets"]["vehicles"], 2),
                "other_assets_value": round(comp["fixed_assets"]["other_assets"], 2),
                "net_worth": round(comp["net_worth_base"], 2),
                "grand_total": round(balance_only_grand_total, 2),
                "allocation_values": comp["allocation_values"],
                "allocation_percentages": comp["allocation_percentages"],
            },
        }

    def fixed_assets_snapshot(self) -> dict:
        from .assets.fixed_assets_snapshot import build_fixed_assets_snapshot
        return build_fixed_assets_snapshot(self.portfolio_components())
