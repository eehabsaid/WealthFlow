from datetime import date

from django.contrib.auth import get_user_model
from django.test import TestCase

from core.models import AssetMortgage, BalanceEntry, Bank, BankCertificate, Currency, FixedAsset
from core.services.financial_advisor import PortfolioOptimizerService, advisor_config
from core.services.financial_advisor.risk_analysis_service import RiskAnalysisService
from core.services.financial_advisor.portfolio_optimizer_service.calculations import emergency_fund_months

User = get_user_model()


class PortfolioEngineTests(TestCase):
    def setUp(self):
        self.user = User.objects.create_user("pf_engine", password="x")
        self.egp = Currency.objects.get_or_create(code="EGP", defaults={"symbol": "E", "name": "Pound"})[0]
        self.bank = Bank.objects.create(owner=self.user, name="B1")

    def _cash(self, amount, bank=None):
        BalanceEntry.objects.create(owner=self.user, title="Cash", balance_type="cash", currency=self.egp,
                                    amount=amount, bank=bank)

    def _home(self, value=1000000, remaining=0):
        home = FixedAsset.objects.create(owner=self.user, name="Flat", asset_type="Real Estate", status="Owned",
                                         purchase_date=date(2025, 1, 1), purchase_price=value, current_market_value=value)
        if remaining:
            AssetMortgage.objects.create(asset=home, loan_amount=remaining, remaining_balance=remaining,
                                         monthly_installment=5000, interest_rate=0, start_date=date(2025, 1, 1),
                                         end_date=date(2030, 1, 1))
        return home

    def test_mortgage_is_a_liability_not_negative_cash_and_allocation_uses_gross_assets(self):
        self._cash(600000)
        self._home(1000000, remaining=400000)
        payload = PortfolioOptimizerService(self.user).payload()
        allocation = payload["allocation"]
        self.assertEqual(allocation["gross_assets"], 1600000.0)
        self.assertEqual(allocation["liabilities_total"], 400000.0)
        self.assertEqual(allocation["net_worth"], 1200000.0)
        self.assertAlmostEqual(sum(allocation["percentages"].values()), 100.0, delta=0.05)
        cash_card = next(c for c in allocation["cards"] if c["key"] == "cash")
        self.assertEqual(cash_card["value"], 600000.0)  # the mortgage did not reduce cash
        self.assertEqual(allocation["liabilities"][0]["end_date"], "2030-01-01")
        self.assertEqual(allocation["liabilities"][0]["monthly_installment"], 5000.0)

    def test_advice_thresholds_are_the_displayed_bands_and_zero_gold_is_flagged(self):
        self._cash(500000)
        bands = advisor_config.get_dict("PORTFOLIO_BANDS")
        recs = {r["key"] for r in PortfolioOptimizerService(self.user).payload()["recommendations"]}
        self.assertEqual(bands["gold"], (10.0, 20.0))
        self.assertIn("portfolio_optimizer_rec_gold_too_low", recs)  # gold = 0 is below its band too

    def test_no_contradiction_between_idle_cash_and_low_emergency_fund(self):
        self._cash(1000)
        self._home(5000000)
        service = PortfolioOptimizerService(self.user, monthly_expenses_override=100000.0)
        recs = {r["key"] for r in service.payload()["recommendations"]}
        self.assertIn("portfolio_optimizer_rec_emergency_fund_low", recs)
        self.assertNotIn("portfolio_optimizer_rec_cash_too_high", recs)

    def test_emergency_fund_is_not_applicable_without_expense_data(self):
        self.assertIsNone(emergency_fund_months(100000.0, 0.0))
        self._cash(100000)
        base = PortfolioOptimizerService(self.user).payload()["expense_baseline"]
        self.assertIsNone(base["emergency_fund_months"])

    def test_certificates_are_not_counted_twice_in_bank_exposure(self):
        self._cash(300000, bank=self.bank)
        BalanceEntry.objects.create(owner=self.user, title="Certs", balance_type="certificate", currency=self.egp,
                                    amount=200000, bank=self.bank)
        BankCertificate.objects.create(owner=self.user, bank=self.bank, currency=self.egp, amount=200000, interest_value=1000,
                                       issue_date=date(2026, 6, 10), expiry_date=date(2028, 6, 10), frequency="monthly",
                                       status="active")
        service = PortfolioOptimizerService(self.user)
        exposure = service._bank_exposure(service.net_worth.portfolio_components())
        cash_left = sum(float(e.amount) for e in BalanceEntry.objects.filter(owner=self.user, balance_type="cash"))
        self.assertEqual(exposure[0]["value"], cash_left + 200000.0)

    def test_portfolio_and_risk_agree_on_concentration(self):
        self._cash(100000, bank=self.bank)
        self._home(900000)
        portfolio = PortfolioOptimizerService(self.user).payload()
        risk = RiskAnalysisService(self.user).payload()
        measures = portfolio["concentration"]["measures"]
        self.assertIn("fixed_asset", portfolio["concentration"]["exceeded"])
        self.assertIn("bank", portfolio["concentration"]["exceeded"])
        by_id = {row["id"]: row for row in risk["breakdown"]}
        self.assertGreater(by_id["asset"]["score"], advisor_config.get_dict("RISK_GOOD_SCORES")["asset"])
        self.assertGreater(by_id["bank"]["score"], advisor_config.get_dict("RISK_GOOD_SCORES")["bank"])
        self.assertEqual(measures["bank"]["pct"], 100.0)

    def test_certificate_gain_is_the_accrued_interest_not_one_period(self):
        self._cash(300000, bank=self.bank)
        BankCertificate.objects.create(owner=self.user, bank=self.bank, currency=self.egp, amount=100000, interest_value=1000,
                                       issue_date=date(2026, 6, 10), expiry_date=date(2028, 6, 10), frequency="monthly",
                                       status="active")
        service = PortfolioOptimizerService(self.user, today=date(2026, 12, 10))
        comp = service.net_worth.portfolio_components()
        row = next(r for r in service._top_assets(comp, 400000.0) if r["type"] == "Certificates")
        self.assertEqual(row["gain"], 6000.0)  # Jul-Dec 10th: six payments of 1,000
        self.assertEqual(row["gain_pct"], 6.0)

    def test_projected_rent_stays_out_of_advisor_cash_but_the_balance_page_keeps_it(self):
        from core.models import AssetRental
        from core.services.balance.net_worth_service import NetWorthService

        self._cash(600000)
        home = self._home(1000000, remaining=400000)
        AssetRental.objects.create(asset=home, monthly_rent=800, occupancy_rate=100,
                                   contract_start=date(2020, 1, 1), contract_end=date(2040, 1, 1))
        service = NetWorthService(self.user)
        comp = service.portfolio_components()
        advisor = service.advisor_components()
        self.assertEqual(advisor["allocation_values"]["type_cash"], 600000.0)
        self.assertEqual(advisor["liquid_assets_total_base"], 600000.0)
        self.assertEqual(advisor["virtual_rental_income_base"], 800.0)
        self.assertEqual(advisor["net_worth_base"], 1200000.0)
        self.assertEqual(advisor["totals_by_currency"], {"EGP": 600000.0})
        self.assertEqual(comp["cash_total_base"], 600000.0 - 400000.0 + 800.0)  # Balance page: unchanged projected view
