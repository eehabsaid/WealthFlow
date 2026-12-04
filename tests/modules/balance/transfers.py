"""Balance module phase 2: Balance Transfer CRUD (Transfer Modal), with balance apply / reverse checks."""

from tests.core.crud_verifier import CrudVerifier
from tests.modules.financial_fixtures import (
    CASH_BALANCE_TITLE,
    DESTINATION_BALANCE_TITLE,
    SOURCE_BALANCE_TITLE,
    BalanceProbe,
    get_financial_fixture_ids,
)


def _moved(amount):
    # The source bank holds two entries (balance + cash): the transfer may debit either, so check their sum.
    return [((SOURCE_BALANCE_TITLE, CASH_BALANCE_TITLE), -amount), ((DESTINATION_BALANCE_TITLE,), amount)]


def _submit(page):
    save_btn = page.query_selector("#globalModal button[type='submit']")
    if save_btn:
        save_btn.click()
        page.wait_for_timeout(800)
    return save_btn is not None


def test_transfers(context, reporter, screenshot_logger):
    # 2. Balance Transfer — API-verified create / edit / delete, and the balances move exactly as they should.
    checker = CrudVerifier(context.page, api_list_url="/api/balance-transfers/", list_key="transfers")
    page = context.page
    try:
        context.goto_route("#balance")
        page.evaluate("if (typeof switchTab === 'function') switchTab('transfers');")
        page.wait_for_timeout(500)

        before_ids = checker.snapshot_ids()
        fixture = get_financial_fixture_ids(page)
        probe = BalanceProbe(page, checker)
        before = probe.read()

        page.evaluate("if (typeof showTransferModal === 'function') showTransferModal();")
        page.wait_for_timeout(600)
        reporter.modals_opened.add("Balance Transfer Modal")
        shot = screenshot_logger.capture(page, "balance", "transfer_modal", "showTransferModal", "open", "ok")
        checker.add_manual_step(page.query_selector("#transferForm") is not None)

        page.select_option("#tr_from_bank", str(fixture["sourceBankId"]))
        page.select_option("#tr_to_bank", str(fixture["destinationBankId"]))
        page.select_option("#tr_currency", str(fixture["currencyId"]))
        page.fill("#tr_amount", "50.00")
        checker.add_manual_step(_submit(page))

        created = checker.verify_created(before_ids, match_field="amount", expected_value="50.00")
        new_id = created.new_id
        parts, passed = [f"Create: {created.detail}"], created.passed
        if new_id is not None:
            ok, detail = probe.expect(before, _moved(50), "Balances after create")
            parts.append(detail)
            passed = passed and ok

            page.evaluate(f"if (typeof showTransferModal === 'function') showTransferModal({new_id});")
            page.wait_for_timeout(600)
            page.fill("#tr_amount", "70.00")
            _submit(page)
            page.evaluate("if (typeof closeModal === 'function') closeModal();")
            edited = checker.verify_field_updated(new_id, "amount", "70.00")
            ok, detail = probe.expect(before, _moved(70), "Balances after edit")
            parts += [f"Edit: {edited.detail}", detail]
            passed = passed and edited.passed and ok

            page.evaluate(f"(async () => {{ if (typeof deleteTransfer === 'function') {{ await deleteTransfer({new_id}); }} }})()")
            page.wait_for_timeout(1200)
            deleted = checker.verify_deleted(new_id)
            ok, detail = probe.expect(before, [], "Balances after delete")
            parts += [f"Delete: {deleted.detail}", detail]
            passed = passed and deleted.passed and ok

        reporter.record_crud("Balance Transfer Entry", checker.steps_passed, max(checker.steps_total, 1))
        reporter.add_step("Balance Transfer CRUD (API-verified)", "Balance & Net Worth", "PASS" if passed else "FAIL", " | ".join(parts), screenshot_path=shot)
    except Exception as ex:
        reporter.record_crud("Balance Transfer Entry", checker.steps_passed, max(checker.steps_total, 1))
        reporter.add_step("Balance Transfer Modal Test", "Balance & Net Worth", "FAIL", f"Exception: {ex}")
