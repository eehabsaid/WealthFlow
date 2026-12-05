from datetime import date, timedelta

from django.contrib.auth import get_user_model
from django.test import TestCase

from ai.services.investigation import data_tools
from core.models import Expense
from core.services.financial_advisor.cash_flow_forecast_service.core import CashFlowForecastService
from core.services.financial_advisor.cash_flow_forecast_service.custom_projection import compute_custom_cash_projection


class CashScopeAndShareTest(TestCase):
    def setUp(self):
        self.user = get_user_model().objects.create_user("scope", password="x")

    def test_each_cash_figure_says_which_cash_it_is(self):
        today = date.today()
        for scope, words in (("base_only", "base-currency cash only"), ("total_liquid", "ALL currencies")):
            result = compute_custom_cash_projection(self.user, today, today + timedelta(days=5), currency_scope=scope)
            self.assertIn(words, result["starting_balance_is"])
        self.assertIn("ALL currencies", CashFlowForecastService(self.user).payload()["cash_scope_note"])

    def test_grouped_sums_come_with_totals_and_shares(self):
        for text, amount in (("a", 25), ("b", 75)):
            Expense.objects.create(owner=self.user, date=date.today(), year=date.today().year, month=date.today().month, description=text, amount=amount, amount_base=amount)
        result = data_tools.query(self.user, {"model": "Expense", "group_by": "description", "aggregate": {"sum": "amount_base"}})
        self.assertEqual([row["share_percent_sum_amount_base"] for row in result["groups"]], [25.0, 75.0])
        self.assertEqual(float(result["all_matching_totals"]["sum_amount_base"]), 100.0)
