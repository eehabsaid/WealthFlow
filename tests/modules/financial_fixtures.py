"""Names and API lookup for disposable E2E financial records, plus a probe that checks balance movements."""

from decimal import Decimal

SOURCE_BANK_NAME = "E2E Funded Source Bank"
DESTINATION_BANK_NAME = "E2E Funded Destination Bank"
SOURCE_BALANCE_TITLE = "E2E Funded Source Balance"
DESTINATION_BALANCE_TITLE = "E2E Funded Destination Balance"
CASH_BALANCE_TITLE = "E2E Funded Source Cash"
FIXTURE_BALANCE = "1000000.00"

_FIXTURE_LOOKUP = """
async ([sourceName, destinationName, sourceTitle, destinationTitle, cashTitle]) => {
    const [bankResponse, balanceResponse] = await Promise.all([
        fetch("/api/banks/"),
        fetch("/api/balance/")
    ]);
    if (!bankResponse.ok || !balanceResponse.ok) {
        return {error: `Fixture lookup failed: banks=${bankResponse.status}, balances=${balanceResponse.status}`};
    }

    const bankData = await bankResponse.json();
    const balanceData = await balanceResponse.json();
    const source = bankData.banks.find((bank) => bank.name === sourceName);
    const destination = bankData.banks.find((bank) => bank.name === destinationName);
    const sourceEntry = balanceData.entries.find((entry) => entry.title === sourceTitle);
    const destinationEntry = balanceData.entries.find((entry) => entry.title === destinationTitle);
    const cashEntry = balanceData.entries.find((entry) => entry.title === cashTitle);
    if (!source || !destination || !sourceEntry || !destinationEntry || !cashEntry) {
        return {error: "Funded E2E bank and balance fixtures are missing; run scripts/e2e_seed.py."};
    }
    if (sourceEntry.bank_id !== source.id || destinationEntry.bank_id !== destination.id ||
        cashEntry.bank_id !== source.id || sourceEntry.currency_id !== cashEntry.currency_id ||
        destinationEntry.currency_id !== sourceEntry.currency_id ||
        Number(sourceEntry.amount) < 100 || Number(cashEntry.amount) < 100) {
        return {error: "Funded E2E balance fixtures do not match their bank and currency."};
    }
    return {
        sourceBankId: source.id,
        destinationBankId: destination.id,
        currencyId: sourceEntry.currency_id
    };
}
"""


def get_financial_fixture_ids(page):
    fixture = page.evaluate(
        _FIXTURE_LOOKUP,
        [
            SOURCE_BANK_NAME,
            DESTINATION_BANK_NAME,
            SOURCE_BALANCE_TITLE,
            DESTINATION_BALANCE_TITLE,
            CASH_BALANCE_TITLE,
        ],
    )
    if not isinstance(fixture, dict) or fixture.get("error"):
        detail = (
            fixture.get("error", "unexpected lookup response")
            if isinstance(fixture, dict)
            else "unexpected lookup response"
        )
        raise RuntimeError(detail)
    return fixture


_BALANCE_READ = """
async (titles) => {
    const response = await fetch("/api/balance/");
    if (!response.ok) return {error: `balance list failed: ${response.status}`};
    const data = await response.json();
    const amounts = {};
    for (const title of titles) {
        const entry = data.entries.find((item) => item.title === title);
        if (!entry) return {error: `fixture balance missing: ${title}`};
        amounts[title] = entry.amount;
    }
    return {amounts};
}
"""

_MIRROR_READ = """
async ([sourceType, sourceId]) => {
    const response = await fetch("/api/expenses/");
    if (!response.ok) return {error: `expense list failed: ${response.status}`};
    const data = await response.json();
    const rows = data.entries.filter((e) => e.source_type === sourceType && e.source_id === sourceId);
    return {count: rows.length, amount: rows.length ? rows[0].amount_base : null};
}
"""

SOURCE_BANK_TITLES = (SOURCE_BALANCE_TITLE, CASH_BALANCE_TITLE)
FIXTURE_TITLES = (SOURCE_BALANCE_TITLE, DESTINATION_BALANCE_TITLE, CASH_BALANCE_TITLE)


class BalanceProbe:
    """Reads the three fixture balances through /api/balance/ and checks apply / reverse effects.

    Every record that moves money (transfer, card payment, renewal fee, certificate) must change exactly the
    balances it should, by exactly the amount, and put them back on delete. Row-exists checks alone never see a
    wrong or missing balance movement. Each expect() call is recorded as one step on the CrudVerifier.
    """

    def __init__(self, page, checker):
        self.page = page
        self.checker = checker

    def read(self):
        result = self.page.evaluate(_BALANCE_READ, list(FIXTURE_TITLES))
        if not isinstance(result, dict) or result.get("error"):
            raise RuntimeError(result.get("error", "unexpected balance response") if isinstance(result, dict) else "unexpected balance response")
        return {title: Decimal(str(amount)) for title, amount in result["amounts"].items()}

    def expect(self, before, groups, label, attempts=5):
        """groups: [((title, ...), delta)]: each group's summed change vs `before`; unlisted fixtures stay unchanged.

        Polls because the balance list can be read while the save / delete request is still committing.
        Returns (ok, detail) and records one step."""
        wanted = [(tuple(titles), Decimal(str(delta))) for titles, delta in groups]
        listed = {title for titles, _ in wanted for title in titles}
        wanted += [((title,), Decimal("0")) for title in FIXTURE_TITLES if title not in listed]
        problems = []
        for attempt in range(attempts):
            after = self.read()
            problems = [
                f"{' + '.join(t.replace('E2E Funded ', '') for t in titles)} moved "
                f"{sum(after[t] - before[t] for t in titles):+} (expected {delta:+})"
                for titles, delta in wanted
                if abs(sum(after[t] - before[t] for t in titles) - delta) >= Decimal("0.01")
            ]
            if not problems:
                break
            if attempt < attempts - 1:
                self.page.wait_for_timeout(500)
        self.checker.add_manual_step(not problems)
        return not problems, (f"{label}: balances moved as expected" if not problems else f"{label}: " + "; ".join(problems))

    def expect_mirror(self, source_type, source_id, amount, label, attempts=5):
        """The system-generated Expense that mirrors a payment / fee: exactly one row with this amount,
        or none at all when amount is None (after delete). Records one step; returns (ok, detail)."""
        problem = ""
        for attempt in range(attempts):
            result = self.page.evaluate(_MIRROR_READ, [source_type, source_id])
            if not isinstance(result, dict) or result.get("error"):
                problem = str(result.get("error") if isinstance(result, dict) else "unexpected expense response")
            elif amount is None:
                problem = "" if result["count"] == 0 else f"{result['count']} mirrored expense(s) left behind"
            elif result["count"] != 1:
                problem = f"expected exactly 1 mirrored expense, found {result['count']}"
            elif abs(Decimal(str(result["amount"])) - Decimal(str(amount))) >= Decimal("0.01"):
                problem = f"mirrored expense is {result['amount']}, expected {amount}"
            else:
                problem = ""
            if not problem:
                break
            if attempt < attempts - 1:
                self.page.wait_for_timeout(500)
        self.checker.add_manual_step(not problem)
        return not problem, (f"{label}: expense mirror correct" if not problem else f"{label}: {problem}")
