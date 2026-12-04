"""Balance endpoints must reject invalid amounts and never mint, lose or overdraw money (regression for real bugs)."""
import json
from decimal import Decimal

from django.contrib.auth.models import User
from django.test import TestCase

from core.models import BalanceEntry, Bank, Currency


class BalanceAmountValidationTests(TestCase):
    def setUp(self):
        self.user = User.objects.create_user("amt_owner", password="pw123456")
        self.cur, _ = Currency.objects.get_or_create(owner=self.user, code="EGP", defaults={"name": "EGP"})
        self.b1 = Bank.objects.create(owner=self.user, name="B1")
        self.b2 = Bank.objects.create(owner=self.user, name="B2")
        self.e1 = self.entry("E1", "bank", self.b1, "1000")
        self.e2 = self.entry("E2", "bank", self.b2, "100")
        self.cash = self.entry("C1", "cash", self.b1, "1000")
        self.client.force_login(self.user)

    def entry(self, title, kind, bank, amount):
        return BalanceEntry.objects.create(owner=self.user, title=title, balance_type=kind, bank=bank,
                                           currency=self.cur, amount=Decimal(amount))

    def call(self, method, url, **body):
        r = getattr(self.client, method)(url, json.dumps(body), content_type="application/json")
        return r.status_code, r.json()

    def amounts(self):
        return {e.title: float(BalanceEntry.objects.get(pk=e.pk).amount) for e in (self.e1, self.e2, self.cash)}

    def transfer(self, **over):
        body = dict(transfer_date="2026-12-01", transfer_type="bank_to_bank", currency_id=self.cur.id,
                    from_bank_id=self.b1.id, to_bank_id=self.b2.id, amount=50)
        body.update(over)
        return self.call("post", "/api/balance-transfers/", **body)

    def test_invalid_transfer_amounts_are_rejected_and_move_nothing(self):
        before = self.amounts()
        for over, key in (({"amount": -500}, "amount_must_be_positive"), ({"amount": 0}, "amount_must_be_positive"),
                          ({"amount": "abc"}, "amount_must_be_positive"),
                          ({"fee": -50}, "fee_cannot_be_negative"), ({"to_bank_id": self.b1.id}, "transfer_same_account")):
            status, data = self.transfer(**over)
            self.assertEqual((status, data["error"]), (400, key), over)
        self.assertEqual(self.amounts(), before)

    def test_valid_transfer_applies_and_delete_reverses(self):
        status, data = self.transfer(amount=50, fee=2)
        self.assertEqual(status, 201)
        self.assertEqual(self.amounts()["E2"], 150)
        self.assertEqual(self.client.delete(f"/api/balance-transfers/{data['id']}/").status_code, 200)
        self.assertEqual(self.amounts(), {"E1": 1000, "E2": 100, "C1": 1000})

    def test_delete_is_refused_when_destination_already_spent_the_money(self):
        _, data = self.transfer(amount=80)
        BalanceEntry.objects.filter(pk=self.e2.pk).update(amount=Decimal("30"))  # 150 received, 120 spent
        r = self.client.delete(f"/api/balance-transfers/{data['id']}/")
        self.assertEqual((r.status_code, r.json()["error"]), (400, "insufficient_balance"))
        self.assertEqual(self.amounts()["E2"], 30)

    def test_edit_keeps_working_for_notes_but_not_when_it_would_overdraw(self):
        _, data = self.transfer(amount=80)
        BalanceEntry.objects.filter(pk=self.e2.pk).update(amount=Decimal("30"))
        url = f"/api/balance-transfers/{data['id']}/"
        self.assertEqual(self.call("put", url, notes="renamed")[0], 200)
        status, err = self.call("put", url, amount=10)  # destination would end at -40
        self.assertEqual((status, err["error"]), (400, "insufficient_balance"))
        self.assertEqual(self.amounts()["E2"], 30)

    def test_card_payment_fee_and_interest_reject_invalid_amounts(self):
        before = self.amounts()
        for url, body in (
            ("/api/credit-card-payments/", dict(payment_date="2026-12-01", bank_id=self.b1.id)),
            ("/api/card-renewal-fees/", dict(fee_date="2026-12-01", bank_id=self.b1.id)),
        ):
            for bad in (-50, 0, "abc"):
                status, data = self.call("post", url, amount_base=bad, **body)
                self.assertEqual((status, data["error"]), (400, "amount_must_be_positive"), (url, bad))
        for bad in (-5, 0):
            status, data = self.call("post", "/api/bank-interests/", interest_date="2026-12-01", bank_id=self.b1.id,
                                     currency_id=self.cur.id, amount=bad)
            self.assertEqual((status, data["error"]), (400, "amount_must_be_positive"))
        self.assertEqual(self.amounts(), before)

    def test_payment_error_for_missing_cash_entry_is_an_i18n_key(self):
        other = Bank.objects.create(owner=self.user, name="NoCash")
        status, data = self.call("post", "/api/credit-card-payments/", payment_date="2026-12-01", bank_id=other.id,
                                 amount_base=10, payment_method="Card")
        self.assertEqual((status, data["error"]), (400, "matching_balance_entry_not_found"))

    def test_interest_delete_and_edit_never_leave_a_negative_balance(self):
        status, data = self.call("post", "/api/bank-interests/", interest_date="2026-12-01", bank_id=self.b2.id,
                                 currency_id=self.cur.id, amount=80)
        self.assertEqual(status, 201)
        self.assertEqual(self.amounts()["E2"], 180)
        BalanceEntry.objects.filter(pk=self.e2.pk).update(amount=Decimal("30"))  # the interest was spent
        url = f"/api/bank-interests/{data['id']}/"
        r = self.client.delete(url)
        self.assertEqual((r.status_code, r.json()["error"]), (400, "insufficient_balance"))
        self.assertEqual(self.call("put", url, notes="renamed")[0], 200)  # editing a note still works
        status, err = self.call("put", url, amount=10)  # would leave 30 - 80 + 10 = -40
        self.assertEqual((status, err["error"]), (400, "insufficient_balance"))
        self.assertEqual(self.amounts()["E2"], 30)
        BalanceEntry.objects.filter(pk=self.e2.pk).update(amount=Decimal("500"))
        self.assertEqual(self.client.delete(url).status_code, 200)
        self.assertEqual(self.amounts()["E2"], 420)
