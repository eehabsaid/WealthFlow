"""Moves salary money in and out of the employer's bank balance."""

from decimal import Decimal

from django.db.models import F

from core.models import BalanceEntry, Currency, SalaryEntry
from core.services.shared.base_currency import get_user_base_code


def adjust_salary_balance(company, owner, delta: Decimal) -> bool:
    """Adds `delta` to the employer's bank balance. False when there is nothing to move or no bank."""
    bank = company.default_bank
    if not delta or not bank:
        return False
    currency = company.current_salary_currency or (
        Currency.objects.filter(code__iexact=get_user_base_code(owner), owner=owner).first()
        or Currency.objects.filter(owner=owner).first()
    )
    entry = BalanceEntry.objects.filter(owner=owner, bank=bank, currency=currency).first()
    if not entry:
        entry = BalanceEntry.objects.create(
            owner=owner, bank=bank, balance_type=BalanceEntry.BalanceType.CASH, currency=currency,
            title=f"{bank.name} Bank Account Balance", amount=Decimal("0.00"),
        )
    entry.amount = F("amount") + delta
    entry.save()
    return True


def apply_bonus_change(salary: SalaryEntry, owner, old_bonus: Decimal) -> None:
    """Deposits or takes back the change in bonus. Bonuses saved before deposits existed are left alone."""
    change = Decimal(str(salary.bonus or 0)) - Decimal(str(old_bonus or 0))
    deposited = max(Decimal("0"), salary.bonus_deposited + change)
    if adjust_salary_balance(salary.company, owner, deposited - salary.bonus_deposited):
        salary.bonus_deposited = deposited
        salary.save(update_fields=["bonus_deposited"])
