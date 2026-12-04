"""Shared E2E flow for records that take money out of a bank's cash balance and mirror an Expense:
Credit Card Payment and Card Renewal Fee. Create / edit / delete are API-verified, and so are the balance
movement and the system-generated expense that mirrors the record."""

from tests.core.crud_verifier import CrudVerifier
from tests.modules.financial_fixtures import CASH_BALANCE_TITLE, BalanceProbe, get_financial_fixture_ids


def _submit(page):
    save_btn = page.query_selector("#globalModal button[type='submit']")
    if save_btn:
        save_btn.click()
        page.wait_for_timeout(800)
    return save_btn is not None


def run_cash_outflow_crud(context, reporter, screenshot_logger, spec):
    page = context.page
    checker = CrudVerifier(page, api_list_url=spec["api_url"], list_key=spec["list_key"])
    entity = spec["entity"]
    try:
        context.goto_route("#balance")
        page.evaluate(f"if (typeof switchTab === 'function') switchTab('{spec['tab']}');")
        page.wait_for_timeout(500)

        before_ids = checker.snapshot_ids()
        fixture = get_financial_fixture_ids(page)
        probe = BalanceProbe(page, checker)
        before = probe.read()

        page.evaluate(f"if (typeof {spec['show_fn']} === 'function') {spec['show_fn']}();")
        page.wait_for_timeout(600)
        reporter.modals_opened.add(f"{entity} Modal")
        shot = screenshot_logger.capture(page, "balance", spec["shot_name"], spec["show_fn"], "open", "ok")
        checker.add_manual_step(page.query_selector(spec["form_selector"]) is not None)

        page.select_option(spec["bank_selector"], str(fixture["sourceBankId"]))
        page.fill(spec["amount_selector"], spec["create_amount"])
        checker.add_manual_step(_submit(page))

        created = checker.verify_created(before_ids, match_field="amount_base", expected_value=spec["create_amount"])
        new_id = created.new_id
        parts, passed = [f"Create: {created.detail}"], created.passed
        if new_id is None:
            raise AssertionError(created.detail)

        def outflow(amount):
            return [((CASH_BALANCE_TITLE,), -float(amount))]

        ok_bal, bal = probe.expect(before, outflow(spec["create_amount"]), "Cash balance after create")
        ok_mir, mir = probe.expect_mirror(spec["mirror_type"], new_id, spec["create_amount"], "After create")
        parts += [bal, mir]
        passed = passed and ok_bal and ok_mir

        page.evaluate(f"if (typeof {spec['show_fn']} === 'function') {spec['show_fn']}({new_id});")
        page.wait_for_timeout(600)
        page.fill(spec["amount_selector"], spec["edit_amount"])
        _submit(page)
        page.evaluate("if (typeof closeModal === 'function') closeModal();")
        edited = checker.verify_field_updated(new_id, "amount_base", spec["edit_amount"])
        ok_bal, bal = probe.expect(before, outflow(spec["edit_amount"]), "Cash balance after edit")
        ok_mir, mir = probe.expect_mirror(spec["mirror_type"], new_id, spec["edit_amount"], "After edit")
        parts += [f"Edit: {edited.detail}", bal, mir]
        passed = passed and edited.passed and ok_bal and ok_mir

        page.evaluate(f"(async () => {{ if (typeof {spec['delete_fn']} === 'function') {{ await {spec['delete_fn']}({new_id}); }} }})()")
        page.wait_for_timeout(1200)
        deleted = checker.verify_deleted(new_id)
        ok_bal, bal = probe.expect(before, [], "Cash balance after delete")
        ok_mir, mir = probe.expect_mirror(spec["mirror_type"], new_id, None, "After delete")
        parts += [f"Delete: {deleted.detail}", bal, mir]
        passed = passed and deleted.passed and ok_bal and ok_mir

        reporter.record_crud(f"{entity} Entry", checker.steps_passed, max(checker.steps_total, 1))
        reporter.add_step(f"{entity} CRUD (API-verified)", "Balance & Net Worth", "PASS" if passed else "FAIL", " | ".join(parts), screenshot_path=shot)
    except Exception as ex:
        reporter.record_crud(f"{entity} Entry", checker.steps_passed, max(checker.steps_total, 1))
        reporter.add_step(f"{entity} Modal Test", "Balance & Net Worth", "FAIL", f"Exception: {ex}")
