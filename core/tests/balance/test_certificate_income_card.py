"""Balance page 'Certificate Income' = interest actually due THIS month (same rule as the Expenses Report)."""

from datetime import date, timedelta

from django.contrib.auth import get_user_model
from django.test import TestCase

from core.models import BalanceEntry, BankCertificate, Currency
from core.services.reports.income_summary_service import build_income_summary

User = get_user_model()


class CertificateIncomeCardTest(TestCase):
    def setUp(self):
        self.user = User.objects.create_user(username="cic_user", password="pass12345")
        self.client.force_login(self.user)
        self.currency = Currency.objects.create(code="EGP", symbol="£", name="Egyptian Pound")
        BalanceEntry.objects.create(
            owner=self.user, title="Cash (EGP)", balance_type=BalanceEntry.BalanceType.CASH,
            bank=None, currency=self.currency, amount=10000000,
        )
        today = date.today()
        self.today = today
        self.last_month_start = (today.replace(day=1) - timedelta(days=1)).replace(day=1)
        self.far = date(today.year + 3, 1, 1)

    def _cert(self, issue, interest, frequency="monthly"):
        return BankCertificate.objects.create(
            owner=self.user, currency=self.currency, amount=100000, interest_value=interest,
            issue_date=issue, expiry_date=self.far, frequency=frequency, status="Active",
        )

    def _card(self):
        return self.client.get("/api/certificate-forecast/").json()["monthly_certificate_income"]

    def test_certificate_opened_this_month_is_not_counted_yet(self):
        self._cert(date(self.today.year - 1, 1, 1), 1000)  # old monthly certificate
        self._cert(self.today, 5000)  # opened today: first interest next month
        self.assertEqual(self._card(), 1000.0)

    def test_quarterly_certificate_only_in_due_month(self):
        self._cert(self.last_month_start, 3000, frequency="quarterly")
        self.assertEqual(self._card(), 0.0)

    def test_card_matches_expenses_report_interest(self):
        self._cert(date(self.today.year - 1, 1, 1), 1000)
        self._cert(self.last_month_start, 2000)
        self._cert(self.today, 5000)
        report = build_income_summary(self.user, year=self.today.year, month=self.today.month)["total_interest"]
        self.assertEqual(self._card(), report)
        self.assertEqual(report, 3000.0)

    def test_no_frequency_keeps_run_rate(self):
        self._cert(self.today, 700, frequency="")
        self.assertEqual(self._card(), 700.0)

    def test_certificate_analytics_and_dashboard_use_month_interest(self):
        self._cert(date(self.today.year - 1, 1, 1), 1000)
        self._cert(self.today, 5000)
        report = self.client.get("/api/reports/certificates/")
        self.assertEqual(report.status_code, 200)
        self.assertEqual(report.json()["summary"]["monthly_interest"], 1000.0)
        dash = self.client.get("/api/dashboard/summary/")
        self.assertEqual(dash.status_code, 200)
        self.assertEqual(dash.json()["certificates"]["monthly_interest"], 1000.0)
