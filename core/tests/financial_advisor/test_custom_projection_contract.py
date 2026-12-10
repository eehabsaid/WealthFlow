import datetime

from django.contrib.auth import get_user_model
from django.test import TestCase

from core.models import BalanceEntry, Currency

URL = "/api/financial-advisor/cash-flow-custom-projection/"
KEYS = {
    "as_of", "target_date", "currency_scope", "starting_balance_is", "excluded_event_types",
    "starting_balance", "projected_balance", "included_events", "excluded_events",
}


class CustomProjectionContractTests(TestCase):
    def setUp(self):
        egp = Currency.objects.get_or_create(code="EGP", defaults={"symbol": "E", "name": "Pound"})[0]
        user = get_user_model().objects.create_user("cp_contract", password="x")
        BalanceEntry.objects.create(owner=user, title="Cash", balance_type="cash", currency=egp, amount=1000)
        self.client.login(username="cp_contract", password="x")
        self.today = datetime.date.today()

    def _ok(self, **params):
        resp = self.client.get(URL, params)
        self.assertEqual(resp.status_code, 200, resp.content)
        body = resp.json()
        self.assertTrue(KEYS <= set(body), KEYS - set(body))
        return body

    def test_default_is_30_days_and_base_only(self):
        body = self._ok()
        self.assertEqual(body["target_date"], (self.today + datetime.timedelta(days=30)).isoformat())
        self.assertEqual(body["currency_scope"], "base_only")
        self.assertEqual(body["starting_balance"], 1000.0)

    def test_twelve_months_ahead(self):
        target = (self.today + datetime.timedelta(days=365)).isoformat()
        self.assertEqual(self._ok(target_date=target)["target_date"], target)

    def test_far_future_date_2060(self):
        self.assertEqual(self._ok(target_date="2060-12-31")["target_date"], "2060-12-31")

    def test_past_and_today_are_rejected(self):
        for value in ((self.today - datetime.timedelta(days=1)).isoformat(), self.today.isoformat()):
            self.assertEqual(self.client.get(URL, {"target_date": value}).status_code, 400)

    def test_garbage_input_is_rejected(self):
        self.assertEqual(self.client.get(URL, {"target_date": "not-a-date"}).status_code, 400)
        self.assertEqual(self.client.get(URL, {"days": "abc"}).status_code, 400)

    def test_both_currency_scopes_work_and_exclusions_are_reported(self):
        base = self._ok(currency_scope="base_only", exclude="expenses")
        total = self._ok(currency_scope="total_liquid")
        self.assertEqual(base["currency_scope"], "base_only")
        self.assertEqual(total["currency_scope"], "total_liquid")
        self.assertEqual(base["excluded_event_types"], ["expenses"])
