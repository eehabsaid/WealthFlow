"""Income figures for the Expenses Report: one calendar month = that month's own values only."""

import calendar
import datetime
from decimal import Decimal

from django.db.models import Sum

from core.models import (
    BankCertificate,
    BankCertificateInterestHistory,
    MonthlyIncomeAdjustment,
    SalaryEntry,
)
from core.services.balance.financial_sync_service import FinancialSyncService
from core.services.certificate.certificate_interest_service import CertificateInterestService

MONTH_NAMES = [
    "january", "february", "march", "april", "may", "june",
    "july", "august", "september", "october", "november", "december",
]


def _certificate_in_period(certificate, start_date, end_date):
    if certificate.issue_date and certificate.issue_date > end_date:
        return False
    if certificate.expiry_date and certificate.expiry_date < start_date:
        return False
    return True


def _scheduled_due_dates(cert, interval, start_date, end_date):
    """Interest due dates (issue date + k * interval months, k >= 1) inside the period.

    The first interest is paid one full interval AFTER issue, so a certificate bought
    this month contributes nothing until its first due date. The interest due on the
    expiry date is included; nothing is due after it.
    """
    helper = CertificateInterestService()
    limit = min(end_date, cert.expiry_date) if cert.expiry_date else end_date
    dates, k = [], 1
    while True:
        due = helper._add_months(cert.issue_date, interval * k)
        if due > limit:
            return dates
        if due >= start_date:
            dates.append(due)
        k += 1


def _active_interest(cert, start_date, end_date):
    interval = CertificateInterestService()._frequency_interval_months(cert.frequency)
    if not interval or not cert.issue_date:
        # No usable schedule (no frequency / no issue date): keep the legacy rule.
        return float(cert.interest_value or 0)
    amounts = {d: float(cert.interest_value or 0) for d in _scheduled_due_dates(cert, interval, start_date, end_date)}
    # A real posting in the period wins over the scheduled figure for the same date and
    # is recognized even when it was posted on an off-schedule date (never duplicated).
    for row in BankCertificateInterestHistory.objects.filter(
        certificate=cert, posting_date__range=(start_date, end_date)
    ):
        amounts[row.posting_date] = float(row.interest_amount or 0)
    return sum(amounts.values())


def _interest_for_period(owner, start_date, end_date):
    total = 0.0
    for cert in BankCertificate.objects.filter(owner=owner):
        if not _certificate_in_period(cert, start_date, end_date):
            continue
        if str(cert.status or "").strip().lower() == "active":
            # Active certificates: interest is recognized in the month it is actually
            # due (issue date + N x frequency), not in the month the certificate is opened.
            total += _active_interest(cert, start_date, end_date)
        else:
            # A certificate that is no longer Active (Closed after maturity,
            # Inactive, ...) must not erase its historical income: recognize
            # only the interest it actually posted in this period, from its
            # interest history (one row per posting, never duplicated).
            total += float(
                BankCertificateInterestHistory.objects.filter(
                    certificate=cert,
                    posting_date__range=(start_date, end_date),
                ).aggregate(total=Sum("interest_amount"))["total"]
                or 0
            )
    return total


def _months_between(start, end):
    """(year, month) pairs of every calendar month the range touches."""
    pairs, y, m = [], start.year, start.month
    while (y, m) <= (end.year, end.month):
        pairs.append((y, m))
        y, m = (y + 1, 1) if m == 12 else (y, m + 1)
    return pairs


def _summary(salary, interest, rental, extra):
    salary, rental = float(salary or 0), float(rental or 0)
    return {
        "total_income": salary + interest + rental + extra,
        "total_salary": salary,
        "total_interest": interest,
        "total_rental_income": rental,
        "manual_income": extra,
    }


def _range_summary(owner, start, end):
    """Income for a custom date range: every month the range touches, interest for certificates active in it."""
    rental_service = FinancialSyncService()
    salary, rental, extra = 0, Decimal("0"), 0.0
    for y, m in _months_between(start, end):
        salary += SalaryEntry.objects.filter(
            company__owner=owner, year=y, month__iexact=MONTH_NAMES[m - 1]
        ).aggregate(total=Sum("paid"))["total"] or 0
        rental += rental_service.rental_income_for_month(owner, y, m)
        extra += manual_income(owner, y, m)
    return _summary(salary, _interest_for_period(owner, start, end), rental, extra)


def manual_income(owner, year, month=None):
    qs = MonthlyIncomeAdjustment.objects.filter(owner=owner, year=year)
    if month:
        qs = qs.filter(month=month)
    return float(qs.aggregate(t=Sum("amount"))["t"] or 0)


def build_income_summary(owner, year=None, month=None, start=None, end=None):
    """Return the income_summary dict. start+end -> that date range; month -> that month only;
    year -> whole year; nothing -> current month."""
    if start and end:
        return _range_summary(owner, start, end)
    today = datetime.date.today()
    if not month and not year:
        year, month = today.year, today.month
    rental_service = FinancialSyncService()

    if month:
        year, month = int(year or today.year), int(month)
        start = datetime.date(year, month, 1)
        end = datetime.date(year, month, calendar.monthrange(year, month)[1])
        salary = SalaryEntry.objects.filter(
            company__owner=owner, year=year, month__iexact=MONTH_NAMES[month - 1]
        ).aggregate(total=Sum("paid"))["total"]
        rental = rental_service.rental_income_for_month(owner, year, month)
        extra = manual_income(owner, year, month)
    else:
        year = int(year)
        start, end = datetime.date(year, 1, 1), datetime.date(year, 12, 31)
        salary = SalaryEntry.objects.filter(company__owner=owner, year=year).aggregate(total=Sum("paid"))["total"]
        rental = sum(
            (rental_service.rental_income_for_month(owner, year, m) for m in range(1, 13)), Decimal("0")
        )
        extra = manual_income(owner, year)

    return _summary(salary, _interest_for_period(owner, start, end), rental, extra)
