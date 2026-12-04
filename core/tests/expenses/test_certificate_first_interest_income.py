"""A certificate's interest is income in the month it is DUE (issue date + N x frequency),
never in the month the certificate is opened."""

from datetime import date

from django.contrib.auth import get_user_model
from django.test import TestCase

from core.models import BalanceEntry, BankCertificate, BankCertificateInterestHistory, Currency
from core.services.reports.income_summary_service import build_income_summary
from core.services.reports.report_service import ReportService

User = get_user_model()


class CertificateFirstInterestTest(TestCase):
    def setUp(self):
        self.user = User.objects.create_user(username="first_int", password="pass12345")
        self.other = User.objects.create_user(username="first_int_o", password="pass12345")
        self.currency = Currency.objects.create(code="EGP", symbol="£", name="Egyptian Pound")
        for owner in (self.user, self.other):
            BalanceEntry.objects.create(
                owner=owner, title="Cash (EGP)", balance_type=BalanceEntry.BalanceType.CASH,
                bank=None, currency=self.currency, amount=10000000,
            )

    def _cert(self, owner=None, **kw):
        data = dict(
            owner=owner or self.user, currency=self.currency, amount=100000, interest_value=1000,
            issue_date=date(2026, 12, 5), expiry_date=date(2029, 12, 5), frequency="monthly", status="Active",
        )
        data.update(kw)
        return BankCertificate.objects.create(**data)

    def _interest(self, year, month):
        return build_income_summary(self.user, year=year, month=month)["total_interest"]

    def test_new_monthly_certificate_pays_from_next_month(self):
        self._cert()
        self.assertEqual(self._interest(2026, 11), 0.0)
        self.assertEqual(self._interest(2026, 12), 0.0)
        self.assertEqual(self._interest(2027, 1), 1000.0)
        self.assertEqual(self._interest(2027, 2), 1000.0)

    def test_old_certificate_still_counts_each_month(self):
        self._cert(issue_date=date(2025, 3, 10), expiry_date=date(2028, 3, 10))
        for month in (10, 11, 12):
            self.assertEqual(self._interest(2026, month), 1000.0)

    def test_quarterly_counts_only_in_due_months(self):
        self._cert(frequency="quarterly", interest_value=3000)
        self.assertEqual(self._interest(2027, 1), 0.0)
        self.assertEqual(self._interest(2027, 2), 0.0)
        self.assertEqual(self._interest(2027, 3), 3000.0)
        self.assertEqual(self._interest(2027, 4), 0.0)

    def test_yearly_and_range_and_year_views(self):
        self._cert(frequency="quarterly", interest_value=3000)
        year = build_income_summary(self.user, year=2027)["total_interest"]
        self.assertEqual(year, 12000.0)
        rng = build_income_summary(self.user, start=date(2026, 12, 1), end=date(2027, 3, 31))["total_interest"]
        self.assertEqual(rng, 3000.0)

    def test_maturity_month_counts_expiry_interest_once(self):
        self._cert(issue_date=date(2026, 9, 12), expiry_date=date(2026, 12, 12))
        self.assertEqual(self._interest(2026, 9), 0.0)
        self.assertEqual(self._interest(2026, 10), 1000.0)
        self.assertEqual(self._interest(2026, 12), 1000.0)
        self.assertEqual(self._interest(2027, 1), 0.0)

    def test_posted_history_is_not_duplicated(self):
        cert = self._cert(issue_date=date(2026, 11, 5), expiry_date=date(2029, 11, 5))
        BankCertificateInterestHistory.objects.create(
            certificate=cert, posting_date=date(2026, 12, 5), posting_period="monthly:2026-12-05",
            interest_amount=1000,
        )
        self.assertEqual(self._interest(2026, 12), 1000.0)

    def test_month_end_issue_day_clamps(self):
        self._cert(issue_date=date(2026, 12, 31), expiry_date=date(2029, 12, 31))
        self.assertEqual(self._interest(2027, 1), 1000.0)
        self.assertEqual(self._interest(2027, 2), 1000.0)

    def test_no_frequency_keeps_legacy_rule(self):
        self._cert(frequency="", issue_date=date(2026, 12, 1))
        self.assertEqual(self._interest(2026, 12), 1000.0)

    def test_owner_isolation_and_pdf_parity(self):
        self._cert(owner=self.other, issue_date=date(2025, 1, 1))
        self._cert()
        self.assertEqual(self._interest(2026, 12), 0.0)
        for ym in ((2026, 12), (2027, 1)):
            screen = build_income_summary(self.user, year=ym[0], month=ym[1])["total_income"]
            self.assertEqual(
                ReportService.get_period_income(self.user, rtype="monthly", year=ym[0], month=ym[1]), screen
            )
