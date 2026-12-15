"""Bank/currency exposure and largest single balance entry.

NOTE (200-line file convention): part of the split of
core/services/financial_advisor/portfolio_optimizer_service.py (659 lines).
"""
from __future__ import annotations

from typing import TYPE_CHECKING, List

from core.models import BalanceEntry, BankCertificate, _is_certificate_active

from .shared import _to_float

if TYPE_CHECKING:
    from django.contrib.auth.models import User


class ExposureMixin:
    # Contract provided by the composed PortfolioOptimizerService (__init__.py);
    # declared for type checkers only (no runtime effect).
    if TYPE_CHECKING:
        owner: "User"

    def _bank_exposure(self, comp: dict) -> List[dict]:
        from core.services.shared.base_currency import get_user_base_code

        rates = comp.get("rates", {})
        bank_totals: dict = {}

        entries = BalanceEntry.objects.select_related("currency", "bank").filter(owner=self.owner)
        for entry in entries:
            # Certificate-type balance rows mirror the BankCertificate records counted below: never twice.
            if not entry.bank_id or entry.balance_type == BalanceEntry.BalanceType.CERTIFICATE:
                continue
            bank_name = entry.bank.name if entry.bank else "-"
            code = str(entry.currency.code if entry.currency else "").upper() or get_user_base_code(self.owner)
            amount = _to_float(entry.amount)
            if code == "GOLD":
                converted = 0.0
            else:
                converted = amount * (_to_float(rates.get(code)) or 0.0)
            bank_totals[bank_name] = bank_totals.get(bank_name, 0.0) + converted

        for cert in BankCertificate.objects.select_related("bank", "currency").filter(owner=self.owner):
            if not _is_certificate_active(cert):
                continue
            bank_name = cert.bank.name if cert.bank else "-"
            code = str(cert.currency.code if cert.currency else "").upper() or get_user_base_code(self.owner)
            amount = _to_float(cert.amount)
            converted = amount * (_to_float(rates.get(code)) or 0.0)
            bank_totals[bank_name] = bank_totals.get(bank_name, 0.0) + converted

        result = [
            {"bank_name": bank_name, "value": round(value, 2)}
            for bank_name, value in bank_totals.items()
            if value > 0
        ]
        result.sort(key=lambda item: item["value"], reverse=True)
        return result

    def _currency_exposure(self, comp: dict) -> List[dict]:
        """Value by currency: cash/bank rows + active certificates (each counted once) + gold. No virtual rows, no liabilities."""
        from core.services.shared.base_currency import get_user_base_code

        rates = comp.get("rates", {})
        base_code = get_user_base_code(self.owner)
        totals: dict = {}

        def add(code: str, amount: float) -> None:
            rate = 1.0 if code == base_code else (_to_float(rates.get(code)) or 0.0)
            totals[code] = totals.get(code, 0.0) + amount * rate

        for item in comp.get("entries", []):
            if str(item.get("id", "")).startswith("virtual-"):
                continue
            if item.get("balance_type") == BalanceEntry.BalanceType.CERTIFICATE:
                continue
            code = str(item.get("currency_code") or "").upper() or base_code
            if code != "GOLD":
                add(code, _to_float(item.get("amount")))
        for cert in BankCertificate.objects.select_related("currency").filter(owner=self.owner):
            if _is_certificate_active(cert):
                add(str(cert.currency.code if cert.currency else "").upper() or base_code, _to_float(cert.amount))
        gold_value = _to_float(comp.get("gold_value_base"))
        if gold_value > 0:
            totals["GOLD"] = gold_value
        rows = [{"code": code, "value": round(value, 2)} for code, value in totals.items() if value > 0]
        rows.sort(key=lambda item: item["value"], reverse=True)
        return rows

    def _largest_balance_entry(self, comp: dict) -> dict:
        from core.services.shared.base_currency import get_user_base_code

        rates = comp.get("rates", {})
        largest = {"title": "-", "value": 0.0}
        rows = BalanceEntry.objects.select_related("currency").filter(owner=self.owner)
        for row in rows:
            code = str(row.currency.code if row.currency else "").upper() or get_user_base_code(self.owner)
            amount = _to_float(row.amount)
            if code == "GOLD":
                continue
            else:
                converted = amount * (_to_float(rates.get(code)) or 0.0)
            if converted > largest["value"]:
                largest = {"title": row.title or "-", "value": round(converted, 2)}
        return largest
