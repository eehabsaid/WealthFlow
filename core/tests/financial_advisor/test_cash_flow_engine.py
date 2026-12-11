from datetime import date

from django.contrib.auth import get_user_model
from django.test import TestCase

from core.models import AssetMortgage, BalanceEntry, Bank, BankCertificate, Currency, Expense, FixedAsset
from core.services.financial_advisor.cash_flow_forecast_service import CashFlowForecastService

User = get_user_model()


class CashFlowEngineTests(TestCase):
    def setUp(self):
        self.user = User.objects.create_user("cf_engine", password="x")
        self.egp = Currency.objects.get_or_create(code="EGP", defaults={"symbol": "E", "name": "Pound"})[0]
        self.bank = Bank.objects.create(owner=self.user, name="B")
        BalanceEntry.objects.create(owner=self.user, title="Cash", balance_type="cash", currency=self.egp, amount=100000)

    def _spend(self, month_start, amount):
        Expense.objects.create(owner=self.user, date=month_start, year=month_start.year, month=month_start.month,
                               amount=amount, amount_base=amount)

    def _baseline_3000(self, today):
        for back in (1, 2, 3):
            index = today.year * 12 + today.month - 1 - back
            self._spend(date(index // 12, index % 12 + 1, 1), 3000)

    def _expense_events(self, payload):
        return [(ev["date"], ev["amount"]) for m in payload["timeline"] for ev in m["events"] if ev["type"] == "expenses"]

    def test_current_month_only_charges_the_remaining_days(self):
        today = date(2026, 12, 10)
        self._baseline_3000(today)
        events = self._expense_events(CashFlowForecastService(self.user, today=today).payload())
        self.assertEqual(events[0], ("2026-12-31", -round(3000 * 21 / 31, 2)))
        self.assertEqual(events[1], ("2027-01-31", -3000.0))

    def test_partial_month_events_say_how_many_days_they_cover(self):
        today = date(2026, 12, 10)
        self._baseline_3000(today)
        december = CashFlowForecastService(self.user, today=today).payload()["timeline"][0]
        expense = next(ev for ev in december["events"] if ev["type"] == "expenses")
        self.assertEqual((expense["days_counted"], expense["days_in_month"]), (21, 31))
        january = CashFlowForecastService(self.user, today=today).payload()["timeline"][1]
        self.assertNotIn("days_counted", next(ev for ev in january["events"] if ev["type"] == "expenses"))

    def test_timeline_always_includes_the_current_month_even_on_the_last_day(self):
        today = date(2026, 12, 31)
        self._baseline_3000(today)
        timeline = CashFlowForecastService(self.user, today=today).payload()["timeline"]
        self.assertEqual(timeline[0]["month"], "2026-12")
        self.assertEqual(timeline[1]["month"], "2027-01")
        self.assertEqual(len(timeline), 13)

    def test_mortgage_stops_at_its_end_date_and_never_exceeds_the_balance(self):
        today = date(2026, 12, 10)
        home = FixedAsset.objects.create(owner=self.user, name="Flat", asset_type="Real Estate", status="Owned",
                                         purchase_date=date(2025, 1, 1), purchase_price=1, current_market_value=1)
        AssetMortgage.objects.create(asset=home, loan_amount=10000, remaining_balance=2500, monthly_installment=1000,
                                     interest_rate=0, start_date=date(2025, 1, 1), end_date=date(2027, 2, 28))
        payments = [
            (ev["date"], ev["amount"])
            for m in CashFlowForecastService(self.user, today=today).payload()["timeline"]
            for ev in m["events"] if ev["type"] == "mortgage_payment"
        ]
        total = round(-sum(a for _, a in payments), 2)
        self.assertEqual(total, 2500.0)  # capped by the remaining balance
        self.assertTrue(all(d <= "2027-02-28" for d, _ in payments))

    def test_at_maturity_certificate_still_produces_its_interest(self):
        today = date(2026, 12, 10)
        BalanceEntry.objects.create(owner=self.user, title="Bank", balance_type="cash", currency=self.egp,
                                    amount=900000, bank=self.bank)
        BankCertificate.objects.create(owner=self.user, bank=self.bank, currency=self.egp, amount=50000, interest_value=4000,
                                       issue_date=date(2026, 6, 10), expiry_date=date(2027, 6, 10),
                                       frequency="at maturity", status="active")
        payload = CashFlowForecastService(self.user, today=today).payload()
        maturity = [ev for m in payload["timeline"] for ev in m["events"] if ev["type"] == "certificate_maturity"]
        self.assertEqual(maturity[0]["amount"], 54000.0)

    def test_missing_exchange_rate_is_a_visible_warning(self):
        today = date(2026, 12, 10)
        odd = Currency.objects.get_or_create(code="ZZZ", defaults={"symbol": "Z", "name": "Nowhere"})[0]
        BalanceEntry.objects.create(owner=self.user, title="Bank", balance_type="cash", currency=odd,
                                    amount=9000, bank=self.bank)
        BankCertificate.objects.create(owner=self.user, bank=self.bank, currency=odd, amount=1000, interest_value=10,
                                       issue_date=date(2026, 6, 10), expiry_date=date(2027, 6, 10),
                                       frequency="monthly", status="active")
        warnings = CashFlowForecastService(self.user, today=today).payload()["warnings"]
        self.assertIn(("cash_flow_warning_missing_rate", "ZZZ"), [(w["key"], w.get("currency")) for w in warnings])

    def test_negative_balance_warning_and_lowest_balance(self):
        today = date(2026, 12, 10)
        BalanceEntry.objects.all().delete()
        BalanceEntry.objects.create(owner=self.user, title="Cash", balance_type="cash", currency=self.egp, amount=1000)
        self._baseline_3000(today)
        payload = CashFlowForecastService(self.user, today=today).payload()
        self.assertIn("cash_flow_warning_negative_balance", [w["key"] for w in payload["warnings"]])
        low = payload["summary"]["lowest_balance"]
        self.assertLess(low["amount"], 0)

    def test_monthly_spending_is_not_reported_as_the_largest_planned_expense(self):
        today = date(2026, 12, 10)
        self._baseline_3000(today)
        summary = CashFlowForecastService(self.user, today=today).payload()["summary"]
        self.assertEqual(summary["largest_planned_expense"]["type"], "none")
        self.assertEqual(summary["estimated_monthly_spending"], 3000.0)
