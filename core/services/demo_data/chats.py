"""Same number of AI chats and messages; every answer is computed from the copied data."""

from django.db.models import Count, Max, Sum

from ai.models import AIConversation, AIMemoryNote, AIMessage
from core.models import BalanceEntry, BankCertificate, Expense, Goal, SalaryEntry


def _facts(user) -> list[tuple[str, str]]:
    facts = []
    for row in Expense.objects.filter(owner=user).values("category__name").annotate(
            total=Sum("amount_base"), number=Count("id")).order_by("-total"):
        name = row["category__name"]
        facts.append((f"How much did I spend on {name}?",
                      f"You spent {row['total']:,.2f} on {name} across {row['number']} expenses."))
    for row in SalaryEntry.objects.filter(company__owner=user).values("year").annotate(
            total=Sum("paid"), best=Max("paid")).order_by("-year"):
        facts.append((f"What salary was paid to me in {row['year']}?",
                      f"{row['total']:,.2f} was paid in {row['year']}; the highest month was {row['best']:,.2f}."))
    for entry in BalanceEntry.objects.filter(owner=user).select_related("currency"):
        facts.append((f"What is the balance of {entry.title}?",
                      f"{entry.title} holds {entry.amount:,.2f} {entry.currency.code}."))
    for goal in Goal.objects.filter(owner=user):
        facts.append((f"How far is my {goal.name}?",
                      f"{goal.current_saved_amount:,.2f} of {goal.target_amount:,.2f} is saved."))
    total = BankCertificate.objects.filter(owner=user, status="Active").aggregate(t=Sum("amount"))["t"]
    if total:
        facts.append(("How much is in active certificates?", f"Active certificates total {total:,.2f}."))
    return facts


def copy_chats(cloner) -> None:
    facts = _facts(cloner.target)
    if not facts:
        return
    conversations = AIConversation.objects.filter(user=cloner.source).order_by("pk")
    order = {row.pk: index for index, row in enumerate(conversations)}

    def fact(conversation_id: int, turn: int) -> tuple[str, str]:
        return facts[(order[conversation_id] + turn) % len(facts)]

    cloner.copy(AIConversation, conversations, "AI chats",
                lambda old, values: values.update(title=fact(old.pk, 0)[0]))
    turns: dict = {}

    def message(old, values):
        asking = old.role == "user"
        turn = turns.get(old.conversation_id, -1) + (1 if asking else 0)
        turns[old.conversation_id] = turn
        question, answer = fact(old.conversation_id, max(turn, 0))
        values.update(content=question if asking else answer, sources=[], tool_calls=[])

    cloner.copy(AIMessage, AIMessage.objects.filter(conversation__user=cloner.source), "AI messages", message)

    def note(old, values):
        values.update(title=f"Demo note {cloner.counts['AI memory notes'] + 1}",
                      body="Show totals in the preferred currency and group them by month.",
                      source_conversation_id=None)
        cloner.counts["AI memory notes"] += 1

    rows = AIMemoryNote.objects.filter(user=cloner.source)
    created = cloner.copy(AIMemoryNote, rows, "AI memory notes", note)
    cloner.counts["AI memory notes"] = len(created)
