"""Balance module phase 2: Balance Transfer CRUD (Transfer Modal). Split out of tests/modules/balance.py."""

from tests.core.crud_verifier import CrudVerifier
from tests.modules.financial_fixtures import get_financial_fixture_ids


def test_transfers(context, reporter, screenshot_logger):
    # 2. Balance Transfer — real, API-verified (was: open modal, screenshot, close — no data entered at all)
    transfer_checker = CrudVerifier(context.page, api_list_url="/api/balance-transfers/", list_key="transfers")
    try:
        context.goto_route("#balance")
        context.page.evaluate("if (typeof switchTab === 'function') switchTab('transfers');")
        context.page.wait_for_timeout(500)

        before_ids = transfer_checker.snapshot_ids()
        fixture = get_financial_fixture_ids(context.page)

        context.page.evaluate("if (typeof showTransferModal === 'function') showTransferModal();")
        context.page.wait_for_timeout(600)
        reporter.modals_opened.add("Balance Transfer Modal")
        shot_tr = screenshot_logger.capture(context.page, "balance", "transfer_modal", "showTransferModal", "open", "ok")
        transfer_checker.add_manual_step(context.page.query_selector("#transferForm") is not None)

        transfer_amount = "50.00"
        context.page.select_option("#tr_from_bank", str(fixture["sourceBankId"]))
        context.page.select_option("#tr_to_bank", str(fixture["destinationBankId"]))
        context.page.select_option("#tr_currency", str(fixture["currencyId"]))
        context.page.fill("#tr_amount", transfer_amount)
        save_btn = context.page.query_selector("#globalModal button[type='submit']")
        if save_btn:
            save_btn.click()
            context.page.wait_for_timeout(800)

        transfer_checker.add_manual_step(save_btn is not None)
        create_result = transfer_checker.verify_created(
            before_ids, match_field="amount", expected_value=transfer_amount
        )
        detail = create_result.detail
        status = "PASS" if create_result.passed else "FAIL"

        reporter.record_crud("Balance Transfer Entry", transfer_checker.steps_passed, max(transfer_checker.steps_total, 1))
        reporter.add_step("Balance Transfer CRUD (API-verified)", "Balance & Net Worth", status, detail, screenshot_path=shot_tr)
    except Exception as ex:
        reporter.record_crud("Balance Transfer Entry", transfer_checker.steps_passed, max(transfer_checker.steps_total, 1))
        reporter.add_step("Balance Transfer Modal Test", "Balance & Net Worth", "FAIL", f"Exception: {ex}")

