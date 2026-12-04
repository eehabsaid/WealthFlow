"""Balance module phase 4: Bank Interest CRUD (funded E2E bank), with balance apply / reverse checks."""

from tests.core.crud_verifier import CrudVerifier
from tests.modules.financial_fixtures import SOURCE_BANK_TITLES, BalanceProbe, get_financial_fixture_ids


def _submit(page):
    save_btn = page.query_selector("#globalModal button[type='submit'], #globalModal .btn-primary-custom, #globalModal button:has-text('Save')")
    if save_btn:
        save_btn.click()
        page.wait_for_timeout(800)
    return save_btn is not None


def test_bank_interest(context, reporter, screenshot_logger):
    # 4. Bank Interest — API-verified create / edit / delete against the funded E2E bank; the interest is credited
    # to that bank's balance and taken back on delete. (The source bank holds a balance and a cash entry; the
    # interest may be credited to either, so their sum is checked.)
    checker = CrudVerifier(context.page, api_list_url="/api/bank-interests/", list_key="bank_interests")
    page = context.page
    try:
        context.goto_route("#balance")
        page.evaluate("if (typeof switchTab === 'function') switchTab('bank_interest');")
        page.wait_for_timeout(500)

        before_ids = checker.snapshot_ids()
        fixture = get_financial_fixture_ids(page)
        probe = BalanceProbe(page, checker)
        before = probe.read()

        page.evaluate("if (typeof showBankInterestModal === 'function') showBankInterestModal();")
        page.wait_for_timeout(600)
        reporter.modals_opened.add("Bank Interest Modal")
        shot = screenshot_logger.capture(page, "balance", "bank_interest_modal", "showBankInterestModal", "open", "ok")
        checker.add_manual_step(page.query_selector("#bankInterestForm") is not None)

        page.select_option("#bi_bank", str(fixture["sourceBankId"]))
        page.select_option("#bi_currency", str(fixture["currencyId"]))
        page.fill("#bi_amount", "75.00")
        checker.add_manual_step(_submit(page))

        created = checker.verify_created(before_ids, match_field="amount", expected_value="75.00")
        new_id = created.new_id
        if new_id is None:
            raise AssertionError(created.detail)
        ok_bal, bal = probe.expect(before, [(SOURCE_BANK_TITLES, 75)], "Balance after create")
        parts, passed = [f"Create: {created.detail}", bal], created.passed and ok_bal

        page.evaluate(f"if (typeof showBankInterestModal === 'function') showBankInterestModal({new_id});")
        page.wait_for_timeout(600)
        page.fill("#bi_amount", "95.00")
        _submit(page)
        page.evaluate("if (typeof closeModal === 'function') closeModal();")
        edited = checker.verify_field_updated(new_id, "amount", "95.00")
        ok_bal, bal = probe.expect(before, [(SOURCE_BANK_TITLES, 95)], "Balance after edit")
        parts += [f"Edit: {edited.detail}", bal]
        passed = passed and edited.passed and ok_bal

        page.evaluate(f"(async () => {{ if (typeof deleteBankInterest === 'function') {{ await deleteBankInterest({new_id}); }} }})()")
        page.wait_for_timeout(1200)
        deleted = checker.verify_deleted(new_id)
        ok_bal, bal = probe.expect(before, [], "Balance after delete")
        parts += [f"Delete: {deleted.detail}", bal]
        passed = passed and deleted.passed and ok_bal

        reporter.record_crud("Bank Interest Entry", checker.steps_passed, max(checker.steps_total, 1))
        reporter.add_step("Bank Interest CRUD (API-verified)", "Balance & Net Worth", "PASS" if passed else "FAIL", " | ".join(parts), screenshot_path=shot)
    except Exception as ex:
        reporter.record_crud("Bank Interest Entry", checker.steps_passed, max(checker.steps_total, 1))
        reporter.add_step("Bank Interest Modal Test", "Balance & Net Worth", "FAIL", f"Exception: {ex}")
