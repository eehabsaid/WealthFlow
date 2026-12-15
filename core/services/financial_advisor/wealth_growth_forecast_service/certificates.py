"""Certificate maturity handling for the wealth forecast: roll over (reinvest) or keep as cash (cashout)."""
from __future__ import annotations

from datetime import date
from typing import TYPE_CHECKING, Any, Callable, Dict, List

from core.models import _is_certificate_active

from core.services.financial_advisor import advisor_config

from .utils import _to_float


class CertificateForecastMixin:
    # Contract provided by the composed WealthGrowthForecastService (service.py) and
    # its sibling mixins; declared for type checkers only (no runtime effect).
    if TYPE_CHECKING:
        today: date
        _get_active_certs: Callable[[], Any]
        _convert_rate: Callable[[str], float]

    def _certificate_rows(self) -> List[Dict[str, Any]]:
        """Active certificates still running today, converted to base currency (own annual rate kept)."""
        rows = []
        for cert in self._get_active_certs():
            if not _is_certificate_active(cert) or not cert.expiry_date or cert.expiry_date <= self.today:
                continue
            rate = self._convert_rate(cert.currency.code if cert.currency else "")
            rows.append({
                "principal": _to_float(cert.amount) * rate,
                "expiry": cert.expiry_date,
                "annual_rate_pct": _to_float(cert.interest_rate),
            })
        return rows

    def _certificate_state(self, portfolio: Dict[str, Any], month_end: date, mode: str, rate_factor: float):
        """(certificate value, cash change vs the cash timeline) at the end of a month."""
        value, cash_adjust = 0.0, 0.0
        for row in portfolio["certificate_rows"]:
            if row["expiry"] > month_end:
                value += row["principal"]
                continue
            if mode != "reinvest":
                continue  # cashout: the timeline already moved principal + interest to cash
            value += row["principal"]
            cash_adjust -= row["principal"]  # principal did not come back as cash
            months_after = (month_end.year - row["expiry"].year) * 12 + month_end.month - row["expiry"].month
            cash_adjust += row["principal"] * (row["annual_rate_pct"] * rate_factor / 100.0 / 12.0) * max(0, months_after)
        return value, cash_adjust

    def _certificate_mode(self, portfolio: Dict[str, Any]) -> str:
        return portfolio.get("certificate_mode") or str(advisor_config.get("WEALTH_CERTIFICATE_DEFAULT_MODE"))
