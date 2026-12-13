import json
from decimal import Decimal

from django.contrib.auth import get_user_model
from django.test import TestCase

from core.models import BalanceEntry, Bank, Company, SalaryEntry

User = get_user_model()


class SalaryBonusBalanceTest(TestCase):
    def setUp(self):
        self.owner = User.objects.create_user(username="earner", password="pass12345")
        self.client.login(username="earner", password="pass12345")
        bank = Bank.objects.create(owner=self.owner, name="Pay Bank")
        self.company = Company.objects.create(owner=self.owner, name="Employer", default_bank=bank)

    def _balance(self):
        return sum((e.amount for e in BalanceEntry.objects.filter(owner=self.owner)), Decimal("0"))

    def _send(self, method, url, body=None):
        resp = getattr(self.client, method)(url, json.dumps(body or {}), content_type="application/json")
        self.assertLess(resp.status_code, 300, resp.content)
        return resp.json()

    def test_bonus_is_deposited_changed_and_taken_back(self):
        pk = self._send("post", "/api/salary/", {
            "company_id": self.company.pk, "year": 2026, "month": "May", "expected": 1000, "bonus": 300})["id"]
        self.assertEqual(self._balance(), Decimal("300"))
        self._send("put", f"/api/salary/{pk}/", {"bonus": 500})
        self.assertEqual(self._balance(), Decimal("500"))
        self._send("delete", f"/api/salary/{pk}/")
        self.assertEqual(self._balance(), Decimal("0"))

    def test_old_bonus_that_never_reached_the_bank_is_not_taken_back(self):
        entry = SalaryEntry.objects.create(company=self.company, year=2020, month="May", bonus=800)
        self._send("put", f"/api/salary/{entry.pk}/", {"bonus": 800, "notes": "edited"})
        self.assertEqual(self._balance(), Decimal("0"))
        self._send("delete", f"/api/salary/{entry.pk}/")
        self.assertEqual(self._balance(), Decimal("0"))

    def test_total_earned_includes_bonus(self):
        SalaryEntry.objects.create(company=self.company, year=2026, month="May", expected=1000, paid=1000, bonus=200)
        total = self.client.get("/api/salary/summary/").json()["grand_total"]
        self.assertEqual((total["total_expected"], total["total_paid"]), (1200.0, 1200.0))
