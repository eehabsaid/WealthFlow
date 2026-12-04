"""Interest an ACTIVE certificate actually earns inside a date range.

Single source of truth shared by the Expenses Report income figures and the
Balance page's certificate income, so both always show the same amount for the same period.
"""

from core.models import BankCertificateInterestHistory
from core.services.certificate.certificate_interest_service import CertificateInterestService


def scheduled_due_dates(cert, interval, start_date, end_date):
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


def active_certificate_interest(cert, start_date, end_date):
    interval = CertificateInterestService()._frequency_interval_months(cert.frequency)
    if not interval or not cert.issue_date:
        # No usable schedule (no frequency / no issue date): keep the legacy rule.
        return float(cert.interest_value or 0)
    amounts = {d: float(cert.interest_value or 0) for d in scheduled_due_dates(cert, interval, start_date, end_date)}
    # A real posting in the period wins over the scheduled figure for the same date and
    # is recognized even when it was posted on an off-schedule date (never duplicated).
    for row in BankCertificateInterestHistory.objects.filter(
        certificate=cert, posting_date__range=(start_date, end_date)
    ):
        amounts[row.posting_date] = float(row.interest_amount or 0)
    return sum(amounts.values())


def current_month_interest(certificates, today=None):
    """Interest due this calendar month across the given ACTIVE certificates (no currency conversion)."""
    import calendar
    from datetime import date

    today = today or date.today()
    start = today.replace(day=1)
    end = today.replace(day=calendar.monthrange(today.year, today.month)[1])
    return sum(active_certificate_interest(cert, start, end) for cert in certificates)
