"""Advisor view of the portfolio components: clean numbers for the Financial Advisor.

Projected (virtual) rows are not cash: a mortgage is a liability and projected rent is a forecast, so both
stay out of cash, liquid assets, allocation and currency totals. The Balance page keeps its own totals.
"""
from __future__ import annotations

from typing import Dict

from core.services.balance.net_worth_service.helpers import _to_float


class NetWorthAdvisorViewMixin:
    def _advisor_view(self, cash_and_banks: float, certificates: float, gold: float, fixed: float,
                      liabilities_total: float, virtual_rent: float, allocation_values: Dict[str, float],
                      totals_by_currency: Dict[str, float]) -> dict:
        gross_assets = cash_and_banks + certificates + gold + fixed
        return {
            "net_worth_base": gross_assets - liabilities_total,
            "gross_assets_base": gross_assets,
            "liabilities_total_base": liabilities_total,
            "liabilities": self._mortgage_liabilities(),
            "virtual_rental_income_base": virtual_rent,
            "liquid_assets_total_base": cash_and_banks + certificates + gold,
            "liquid_cash_certificates_base": cash_and_banks + certificates,  # D2: the one shared liquid-assets definition
            "allocation_values": dict(allocation_values, type_cash=cash_and_banks),
            "totals_by_currency": totals_by_currency,
        }

    @staticmethod
    def _gross_shares(advisor: dict) -> Dict[str, float]:
        """Each asset class as a percentage of gross assets, so the shares add up to 100."""
        gross = advisor["gross_assets_base"]
        return {k: round(v / gross * 100, 2) if gross > 0 else 0.0 for k, v in advisor["allocation_values"].items()}

    def advisor_components(self) -> dict:
        """portfolio_components with the advisor's clean numbers: no projected rent / mortgage rows in cash,
        liquid assets, allocation or currency totals; mortgages are exposed as liabilities."""
        comp = self.portfolio_components()
        return {**comp, **comp["advisor"]}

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
