"""Banks, employers, balances, certificates, movements and expenses."""

from core.models import (
    BalanceEntry, BalanceTransfer, Bank, BankCertificate, BankCertificateInterestHistory, BankInterest,
    CardRenewalFee, CertificateStatus, Company, Currency, ExpenseCategory, ExpenseSubcategory,
    GoldPuritySetting, GoldTypeSetting, SalaryEntry,
)
from core.services.demo_data.scrub import BANK_NAMES, COMPANY_NAMES


def _bank(number_of):
    def change(old, values):
        number = number_of[old.pk]
        values.update(account_number=f"DEMO-ACC-{number:04}", card_id=f"DEMO-CARD-{number:04}",
                      customer_id=f"DEMO-{number:04}", customer_name="Test User",
                      swift_code=f"DEMOEGX{number}" if old.swift_code else "")
    return change


def _balance_exists(cloner, row) -> bool:
    """The target's own balances are kept; a matching source balance is not copied over them."""
    return BalanceEntry.objects.filter(
        owner=cloner.target, balance_type=row.balance_type, purity=row.purity,
        bank_id=cloner.ids[Bank].get(row.bank_id), currency_id=cloner.ids[Currency].get(row.currency_id),
    ).exists()


def copy_money(cloner) -> None:
    source = cloner.source
    banks = Bank.objects.filter(owner=source).order_by("pk")
    companies = Company.objects.filter(owner=source).order_by("pk")
    cloner.scrub.learn([b.name for b in banks], BANK_NAMES)
    cloner.scrub.learn([n for c in companies for n in (c.name, c.display_name, c.group_name)], COMPANY_NAMES)

    cloner.match_or_copy(Currency, ("code",), "Currencies")
    cloner.match_or_copy(CertificateStatus, ("name",), "Certificate statuses")
    cloner.match_or_copy(GoldTypeSetting, ("name",), "Gold types")
    cloner.match_or_copy(GoldPuritySetting, ("key",), "Gold purities")
    cloner.match_or_copy(ExpenseCategory, ("name",), "Expense categories")
    cloner.copy(Bank, banks, "Banks", _bank({b.pk: i + 1 for i, b in enumerate(banks)}))
    cloner.copy(Company, companies, "Employers")
    cloner.copy(SalaryEntry, SalaryEntry.objects.filter(company__owner=source), "Salary months")

    keep = [r.pk for r in BalanceEntry.objects.filter(owner=source) if not _balance_exists(cloner, r)]
    cloner.copy(BalanceEntry, BalanceEntry.objects.filter(pk__in=keep), "Balance accounts")
    cloner.copy(BalanceTransfer, BalanceTransfer.objects.filter(owner=source), "Transfers")
    cloner.copy(BankInterest, BankInterest.objects.filter(owner=source), "Bank interest")
    cloner.copy(CardRenewalFee, CardRenewalFee.objects.filter(owner=source), "Card renewal fees",
                lambda old, values: values.update(card_label="Demo card"))
    cloner.copy(BankCertificate, BankCertificate.objects.filter(owner=source), "Certificates")
    cloner.copy(BankCertificateInterestHistory,
                BankCertificateInterestHistory.objects.filter(certificate__owner=source),
                "Certificate interest postings")
    _subcategories(cloner, ExpenseSubcategory)


def _subcategories(cloner, model) -> None:
    mapping = cloner.ids.setdefault(model, {})
    missing = []
    for row in model.objects.filter(category__owner=cloner.source):
        found = model.objects.filter(category_id=cloner.ids[ExpenseCategory][row.category_id], name=row.name).first()
        if found:
            mapping[row.pk] = found.pk
        else:
            missing.append(row.pk)
    cloner.copy(model, model.objects.filter(pk__in=missing), "Expense subcategories")
