"""The records a person creates in the journey, and the money rules they must respect."""

from tests.human.crud import run_crud
from tests.human.store import rows


def _page(route):
    return lambda session: session.human.go(route)


def _settings(tab):
    def go(session):
        session.human.go("settings-languages")
        page = session.human.page
        target = page.locator(f"#main-content .wf-tab[onclick*=\"'{tab}'\"]")
        if not target.is_visible():
            session.human.click(page.locator("#main-content .wf-more-toggle:visible").first)
        session.human.click(target)

    return go


def _accounts_tab(session):
    session.human.go("balance")
    page = session.human.page
    tab = page.locator("#bal-tab-accounts")
    if not tab.is_visible():
        session.human.click(page.locator("#main-content .wf-more-toggle:visible").first)
    session.human.click(tab)


def _specs():
    return {
        "expense category": dict(go=_settings("settings-categories"), table="core_expensecategory",
            opener="showCategoryModal", saver="saveCategory", deleter="deleteCategory", texts=[("#catName", "name")]),
        "budget": dict(go=_page("budgets"), table="core_budget", opener="showBudgetModal", json_opener=True,
            saver="saveBudget", deleter="deleteBudget", texts=[("#bName", "name")], fills=[("#bAmount", "1234.56")]),
        "expense": dict(go=_page("expenses"), table="core_expense", opener="showExpenseModal", saver="saveExpense",
            deleter="deleteExpense", texts=[("#eDesc", "description"), ("#eNotes", "notes")],
            fills=[("#eAmount", "10.25")], picks=[("#eMethod", "Cash"), ("#eCurrency", "EGP")]),
        "company": dict(go=_settings("settings-companies"), table="core_company", opener="showCompanyModal",
            saver="saveCompany", deleter="deleteCompany", texts=[("#cName", "name"), ("#cPayrollNotes", "payroll_notes")]),
        "bank": dict(go=_settings("settings-banks"), table="core_bank", opener="showBankModal",
            saver="saveBank", deleter="deleteBank", texts=[("#bnName", "name"), ("#bnCustName", "customer_name")]),
        "balance account": dict(go=_accounts_tab, table="core_balanceentry", opener="showBalanceModal",
            saver="saveBalanceEntry", deleter="deleteBalanceEntry", texts=[("#bTitle", "title"), ("#bNotes", "notes")],
            fills=[("#bAmount", "5.5")], picks=[("#bbalance_type", "Cash"), ("#bCurrency", "EGP")]),
    }


def _money():
    return rows("SELECT id, round(amount, 2) FROM core_balanceentry ORDER BY id")


def run_all_crud(session):
    for name, spec in _specs().items():
        before = _money()
        run_crud(session, name, spec)
        after = _money()
        changed = [] if before == after else [f"balances differ after create/edit/delete: {sorted(set(before) ^ set(after))}"]
        session.record(f"MONEY unchanged after {name} round trip", changed)
