from decimal import Decimal

from django.contrib.auth import get_user_model
from django.core.management import call_command
from django.core.management.base import CommandError
from django.test import TestCase

from ai.models import AIConversation, AIMessage
from core.models import (
    BalanceEntry, Bank, Company, Currency, Expense, ExpenseCategory, FixedAsset, SalaryEntry, UserProfile,
)
from core.services.demo_data import seed_demo_data

User = get_user_model()


class DemoDataSeedTest(TestCase):
    def setUp(self):
        self.source = User.objects.create_user(username="source", password="pass12345")
        self.target = User.objects.create_user(username="target", password="pass12345")
        UserProfile.objects.update_or_create(user=self.source, defaults={"preferred_currency": "EGP"})
        egp, _ = Currency.objects.get_or_create(owner=self.source, code="EGP", defaults={"name": "Egyptian Pound"})
        Currency.objects.get_or_create(owner=self.source, code="USD", defaults={"name": "US Dollar"})
        bank = Bank.objects.create(owner=self.source, name="Real Bank", account_number="123456789")
        company = Company.objects.create(owner=self.source, name="Real Employer")
        SalaryEntry.objects.create(company=company, year=2026, month="January", expected=1000, paid=1000)
        BalanceEntry.objects.create(owner=self.source, title="Real Bank Balance", balance_type="cash",
                                    bank=bank, currency=egp, amount=5000)
        food, _ = ExpenseCategory.objects.get_or_create(owner=self.source, name="Food")
        Expense.objects.create(owner=self.source, category=food, amount=200, amount_base=200,
                               date="2026-01-05", year=2026, month=1, payment_method="Cash", description="Secret name",
                               currency=egp)
        chat = AIConversation.objects.create(user=self.source, title="Private title")
        AIMessage.objects.create(conversation=chat, role="user", content="private question")
        AIMessage.objects.create(conversation=chat, role="assistant", content="private answer")

    def _mine(self, model, **path):
        return model.objects.filter(**(path or {"owner": self.target}))

    def test_copies_same_volume_with_disguised_names_and_scaled_money(self):
        seed_demo_data(self.source, self.target, "0.5", extras=False)
        self.assertEqual(self._mine(SalaryEntry, company__owner=self.target).get().paid, Decimal("500.00"))
        self.assertEqual(self._mine(BalanceEntry).get().amount, Decimal("2500.00"))
        self.assertEqual(self._mine(Expense).get().amount_base, Decimal("100.00"))
        self.assertNotIn("Real", self._mine(Bank).get().name + self._mine(Company).get().name)
        self.assertNotIn("Real", self._mine(BalanceEntry).get().title)
        self.assertNotEqual(self._mine(Bank).get().account_number, "123456789")
        self.assertNotIn("Secret", self._mine(Expense).get().description)
        messages = self._mine(AIMessage, conversation__user=self.target)
        self.assertEqual(messages.count(), 2)
        self.assertFalse(any("private" in m.content for m in messages))

    def test_source_account_is_not_changed_and_second_run_is_refused(self):
        seed_demo_data(self.source, self.target, "0.5", extras=False)
        self.assertEqual(Bank.objects.get(owner=self.source).name, "Real Bank")
        self.assertEqual(BalanceEntry.objects.get(owner=self.source).amount, Decimal("5000.00"))
        with self.assertRaises(CommandError):
            call_command("seed_demo_data", username="target", source="source")
        self.assertEqual(Bank.objects.filter(owner=self.target).count(), 1)

    def test_extra_records_fill_pages_the_source_leaves_empty(self):
        counts = seed_demo_data(self.source, self.target, "0.5")
        self.assertEqual(counts["Rent receipts"], 6)
        self.assertEqual(self._mine(FixedAsset).count(), 2)
        self.assertEqual(Bank.objects.filter(owner=self.source).count(), 1)
