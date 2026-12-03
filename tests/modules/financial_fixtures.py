"""Names and API lookup for disposable E2E financial records."""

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
