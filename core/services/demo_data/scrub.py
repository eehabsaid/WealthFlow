"""Replaces real names and free text, and scales money by one factor."""

import re
from decimal import Decimal

COMPANY_NAMES = ["Orbit Data Works", "Lotus Systems", "Pyramid Soft", "Delta Industrial Tech",
                 "Cedar Health IT", "Sphinx Medical Solutions", "Horizon Digital", "Falcon Analytics"]
BANK_NAMES = ["Crescent Trust Bank", "Delta National Bank", "Nile Capital Bank", "Union Gulf Bank"]
MONEY_FIELDS = {
    "amount", "amount_base", "amount_usd", "paid", "expected", "bonus", "bonus_deposited", "gross", "fee",
    "current_salary_amount", "current_gross_amount", "bonus_amount", "per_diem_amount",
    "interest_value", "interest_amount", "target_amount", "current_saved_amount", "purchase_price",
    "purchase_price_usd", "current_market_value", "market_value", "last_estimated_market_price",
    "limit_base", "spent_base", "weight", "purchase_weight",
}


class Scrubber:
    def __init__(self, factor: str | Decimal):
        self.factor = Decimal(str(factor))
        self.names: dict[str, str] = {}

    def money(self, value):
        if value is None:
            return None
        return (Decimal(str(value)) * self.factor).quantize(Decimal("0.01"))

    def learn(self, real_names, fakes) -> None:
        for index, real in enumerate(dict.fromkeys(n for n in real_names if n)):
            suffix = f" {index // len(fakes) + 1}" if index >= len(fakes) else ""
            self.names.setdefault(real, fakes[index % len(fakes)] + suffix)

    def text(self, value: str) -> str:
        """Swaps every known real name, longest first, and rescales printed amounts."""
        for real in sorted(self.names, key=len, reverse=True):
            value = value.replace(real, self.names[real])
        return re.sub(r"\d{1,3}(?:,\d{3})+\.\d{2}",
                      lambda m: f"{self.money(m.group().replace(',', '')):,.2f}", value)

    def params(self, data: dict) -> dict:
        keys = ("amount", "cost", "price", "payment", "expense", "income", "installment", "monthly")
        return {
            key: float(self.money(value))
            if isinstance(value, (int, float)) and not key.endswith("pct") and any(k in key for k in keys)
            else value
            for key, value in data.items()
        }
