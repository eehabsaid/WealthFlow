"""P10: one AI answer computes each advisor service at most once, and the numbers in the AI context equal the screens."""
from datetime import date
from unittest import mock

from django.contrib.auth import get_user_model
from django.test import TestCase

from ai.services.context_builder_service import ContextBuilderService
from core.models import BalanceEntry, Currency, Expense
from core.services.financial_advisor import registry

QUESTIONS = {
    "cash": "How many months of expenses does my cash cover and what is my cash flow forecast?",
    "goals": "How are my financial goals doing?",
    "risk": "What is my risk score and stress test?",
    "commitments": "What upcoming bills and commitments do I have?",
}


def _numbers(value, found=None):
    found = [] if found is None else found
    if isinstance(value, dict):
        for item in value.values():
            _numbers(item, found)
    elif isinstance(value, list):
        for item in value:
            _numbers(item, found)
    elif isinstance(value, (int, float)) and not isinstance(value, bool):
        found.append(value)
    return found


class AiContextConsistencyTests(TestCase):
    def setUp(self):
        egp = Currency.objects.get_or_create(code="EGP", defaults={"symbol": "E", "name": "Pound"})[0]
        self.user = get_user_model().objects.create_user("ctx_u", password="x")
        BalanceEntry.objects.create(owner=self.user, title="Wallet", balance_type="cash", currency=egp, amount=50000)
        for month in (9, 10, 11):
            Expense.objects.create(owner=self.user, date=date(2026, month, 5), year=2026, month=month, amount=1000, amount_base=1000)
        self.client.login(username="ctx_u", password="x")

    def _spied(self):
        counts = {}

        def wrap(key, original):
            def spy(owner, today):
                counts[key] = counts.get(key, 0) + 1
                return original(owner, today)
            return spy

        return counts, {key: wrap(key, fn) for key, fn in registry.ADVISOR_SERVICE_PROVIDERS.items()}

    def test_each_advisor_service_runs_at_most_once_per_answer(self):
        from ai.packs import advisor_batch

        for question in QUESTIONS.values():
            counts, spies = self._spied()
            with mock.patch.dict(registry.ADVISOR_SERVICE_PROVIDERS, spies):
                with advisor_batch():  # the chat view wraps the whole answer
                    ContextBuilderService().assemble_messages(question, [], self.user)
                    for key in list(counts):  # tools / executors asking again later in the same answer
                        registry.get_financial_advisor_payload(key, self.user)
            self.assertTrue(counts, question)
            self.assertTrue(all(n == 1 for n in counts.values()), (question, counts))

    def test_context_numbers_equal_the_numbers_on_screen(self):
        overview = self.client.get("/api/financial-advisor/overview/").json()
        basis = self.client.get("/api/financial-advisor/data-basis/").json()
        expectations = {
            "cash": [basis["emergency_fund_months"]],
            "goals": [overview["goals"]["total"]],
            "risk": [overview["risk"]["score"]] if overview["risk"].get("has_data") else [],
        }
        for name, wanted in expectations.items():
            messages, sources = ContextBuilderService().assemble_messages(QUESTIONS[name], [], self.user)
            context = messages[0]["content"]
            self.assertTrue(sources, name)
            for number in wanted:
                shown = {f"{number:g}", f"{number:.1f}", f"{number:.2f}", str(int(number))}
                self.assertTrue(any(text in context for text in shown), (name, number))
