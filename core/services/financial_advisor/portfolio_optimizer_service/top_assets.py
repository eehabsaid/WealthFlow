"""Top-10 asset breakdown across fixed asset types and certificates.

NOTE (200-line file convention): part of the split of
core/services/financial_advisor/portfolio_optimizer_service.py (659 lines).
Kept in its own file since it's the single largest method on the service.
"""
from __future__ import annotations

from datetime import date
from typing import TYPE_CHECKING, Dict, List

from core.models import BankCertificate, FixedAsset, _is_certificate_active

from .shared import _to_float

if TYPE_CHECKING:
    from django.contrib.auth.models import User


class TopAssetsMixin:
    # Contract provided by the composed PortfolioOptimizerService (__init__.py);
    # declared for type checkers only (no runtime effect).
    if TYPE_CHECKING:
        owner: "User"
        today: date

    def _top_assets(self, comp: dict, total_portfolio: float) -> List[dict]:
        rows: List[dict] = []
        rates = comp.get("rates", {})
        from core.services.shared.base_currency import get_user_base_code

        fixed_assets = list(FixedAsset.objects.filter(owner=self.owner, status="Owned").order_by("name"))
        by_type: Dict[str, List[FixedAsset]] = {
            "Real Estate": [],
            "Vehicles": [],
            "Other Assets": [],
        }
        for asset in fixed_assets:
            if str(asset.asset_type or "") == "Gold":
                continue
            by_type.setdefault(str(asset.asset_type or "Other Assets"), []).append(asset)

        def _asset_group(group_key: str, type_name: str, default_name_key: str):
            items = by_type.get(group_key, [])
            if not items:
                return
            count = len(items)
            serialized_items = [item.to_dict() for item in items]
            total_value = sum(_to_float(data.get("current_market_value")) for data in serialized_items)
            total_investment = sum(_to_float(data.get("total_investment")) for data in serialized_items)
            gain = sum(_to_float(data.get("gain_loss")) for data in serialized_items)
            if count == 1:
                name = items[0].name
            else:
                name = f"{type_name} ({count})"
            rows.append(
                {
                    "asset": name,
                    "asset_name_key": default_name_key if count == 0 else "",
                    "type": type_name,
                    "value": round(total_value, 2),
                    "portfolio_pct": round((total_value / total_portfolio) * 100.0 if total_portfolio > 0 else 0.0, 2),
                    "gain": round(gain, 2),
                    "gain_pct": round((gain / total_investment) * 100.0, 2) if total_investment > 0 else 0.0,
                    "count": count,
                }
            )

        _asset_group("Real Estate", "Real Estate", "portfolio_optimizer_asset_real_estate")
        _asset_group("Vehicles", "Vehicles", "portfolio_optimizer_asset_vehicles")
        gold_value = _to_float(comp.get("gold_value_base"))
        if gold_value > 0:
            # Gold is valued from the balance (GOLD entries), exactly as in net worth; a FixedAsset of type
            # "Gold" is not part of net worth, so it is never listed (no double count, no mismatch).
            rows.append({
                "asset": "Gold Holdings", "asset_name_key": "portfolio_optimizer_asset_gold", "type": "Gold Holdings",
                "value": round(gold_value, 2),
                "portfolio_pct": round((gold_value / total_portfolio) * 100.0 if total_portfolio > 0 else 0.0, 2),
                "gain": 0.0, "gain_pct": 0.0, "count": 1,
            })
        _asset_group("Other Assets", "Other Assets", "portfolio_optimizer_asset_other_assets")

        active_certs = [c for c in BankCertificate.objects.select_related("currency").filter(owner=self.owner) if _is_certificate_active(c)]
        cert_count = len(active_certs)
        if cert_count > 0:
            cert_value = 0.0
            cert_gain = 0.0
            for cert in active_certs:
                code = str(cert.currency.code if cert.currency else "").upper() or get_user_base_code(self.owner)
                amount = _to_float(cert.amount)
                converted = amount * (_to_float(rates.get(code)) or 0.0)
                cert_value += converted
                cert_gain += self._accrued_interest(cert) * (_to_float(rates.get(code)) or 0.0)
            rows.append(
                {
                    "asset": f"Certificates ({cert_count})",
                    "asset_name_key": "",
                    "type": "Certificates",
                    "value": round(cert_value, 2),
                    "portfolio_pct": round((cert_value / total_portfolio) * 100.0 if total_portfolio > 0 else 0.0, 2),
                    "gain": round(cert_gain, 2),
                    "gain_pct": round((cert_gain / cert_value) * 100.0, 2) if cert_value > 0 else 0.0,
                    "count": cert_count,
                }
            )

        rows.sort(key=lambda item: item["value"], reverse=True)
        return rows[:10]

    def _accrued_interest(self, cert) -> float:
        """Interest earned so far (every scheduled payment up to today), not a single period's interest."""
        from core.services.certificate.certificate_interest_service import CertificateInterestService

        service = CertificateInterestService()
        interval = service._frequency_interval_months(cert.frequency)
        if not interval or not cert.issue_date:
            return 0.0
        periods, index = 0, 1
        while True:
            due = service._scheduled_due_date(cert.issue_date, interval, index)
            if due > self.today or (cert.expiry_date and due > cert.expiry_date):
                break
            periods += 1
            index += 1
        return periods * _to_float(cert.interest_value)
