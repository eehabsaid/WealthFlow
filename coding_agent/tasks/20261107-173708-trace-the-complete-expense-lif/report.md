# Task 20261107-173708-trace-the-complete-expense-lif
Goal: Trace the complete expense lifecycle in WealthFlow, from creating an expense in the frontend through the API and backend services to its effect on account balances.

Cover:
1. Frontend entry points, API calls, and request payloads.
2. Backend URLs, views, validation, and ExpenseService functions.
3. Currency conversion and amount_base calculation.
4. How balance changes are applied and reversed.
5. How system-generated fixed-asset expense mirrors are handled differently from normal expenses.
6. Relevant automated tests for these flows.

For every stage, identify the exact file, class/function, and sequence of calls. Distinguish confirmed behavior from assumptions. Identify any gaps or inconsistencies you find.

This is strictly read-only. Do not modify, create, or delete files. Do not run tests or commands. Finish with a concise end-to-end flow summary.
Status: ANSWERED

## Answer (no file changes were made)
Expense lifecycle in WealthFlow (read-only trace, confirmed by reading the code):

1) FRONTEND (static/js/expenses/)
- Entry: dashboard.js 'Add Expense' button → modal.js renders the form (add/edit) or a read-only view for mirrored expenses (modal.js:105-123).
- API call: api.js saveExpense(expId) builds the payload {date, amount, category_id, subcategory_id, description, payment_method, bank_id, currency_id, notes} and does fetch POST /api/expenses/ (create) or PUT /api/expenses/<id>/ (edit). deleteExpense(id) does DELETE /api/expenses/<id>/. On success it calls renderExpenses() + refreshFinancialViewsAfterExpenseChange().
- NOTE: api.js sends headers {Content-Type: application/json} only — I did not see an explicit X-CSRFToken header in this file (potential gap vs the frontend skill; cookie-based CSRF may handle it).

2) URL → VIEW
- core/urls/financial_core_urls.py:55-56 maps /api/expenses/ → ExpenseListView, /api/expenses/<int:pk>/ → ExpenseDetailView (core/views/expense_views.py).
- ExpenseListView.post: _api_auth_required → parse_json_body → ExpenseService.create_expense(data, request.user); maps ValueError codes to JSON (bank_account_required 400, matching_balance_entry_not_found 400, insufficient_balance 400, exchange_rate_missing 400, category_not_found 404). Returns exp.to_dict() 201.
- ExpenseDetailView.put → ExpenseService.update_expense; .delete → ExpenseService.delete_expense (readonly_mirrored_expense → 400).

3) SERVICE (core/services/expenses/expense_service.py, ExpenseService)
- create_expense: validates payment_method/bank (bank_account_required), category ownership (category_not_found); in transaction.atomic: amount=Decimal, if currency_id set → CurrencyConversionService.strict_rate(curr.code, get_user_base_code(owner), target_date=d) (raises exchange_rate_missing); amount_base = amount * rate. If _expense_affects_balance (cash/bank/card): _get_target_cash_balance_entry → missing → matching_balance_entry_not_found; amount > entry.amount → insufficient_balance. Creates Expense, then _apply_expense_balance_delta(payment_method, bank_id, -amount, ...) to deduct balance.
- update_expense: get_object_or_404 by owner; if is_readonly_mirror → readonly_mirrored_expense. Recomputes rate/amount_base if amount/currency/date changed. Balance check: restores nothing yet, computes available_balance (adds previous_amount if same target entry), rejects insufficient_balance; then _apply_expense_balance_delta(previous..., +previous_amount) to reverse old deduction, exp.save(), _apply_expense_balance_delta(new..., -new_amount) to apply new.
- delete_expense: mirror check, then _apply_expense_balance_delta(..., +amount) to restore balance, exp.delete().

4) BALANCE HELPERS (core/services/expenses/expense_balance_helpers.py)
- _normalize_expense_payment_method maps bank/bank transfer/bank_transfer→bank, card→card, cash→cash.
- _get_target_cash_balance_entry: BalanceEntry (balance_type=CASH) with select_for_update; filters currency (or base/CASH fallback); cash → bank isnull, else bank_id; order_by id first.
- _apply_expense_balance_delta: skips if method doesn't affect balance or delta 0; re-fetches entry; if negative result < 0 → insufficient_balance; entry.amount += delta; save(update_fields=['amount']).
- Reversal is just the opposite-sign delta through the same helper (update restores old amount before applying new; delete restores amount).

5) FIXED-ASSET MIRRORS (handled differently)
- Signals in core/models/fixed_assets_history/{renovation,acquisition_cost,furniture}.py (post_save/post_delete) call core/services/fixed_assets/asset_expense_mirror_service.py (sync_renovation_mirror / sync_acquisition_cost_mirror / sync_furniture_mirror / delete_*_mirror).
- These call core/services/shared/expense_mirror_engine.py sync_mirror(): get_or_create 'Fixed Assets' category + subcategory; if amount<=0 → delete_mirror; else Expense.objects.update_or_create(source_type, source_id, defaults={amount=amount_base, exchange_rate=1, amount_base=amount, currency=base_currency(owner), payment_method mapped (bank→Bank Transfer), notes}).
- KEY DIFFERENCE: mirrors bypass ExpenseService entirely — no balance deduction, no insufficient_balance check (mirror docstring: 'without ever touching balance'). They set Expense.source_type/source_id, so is_readonly_mirror=True (core/models/expenses.py:150-151) and ExpenseService.update/delete raise readonly_mirrored_expense. Frontend shows a read-only modal.

6) TESTS
- core/tests/expenses/test_expense_balance_integration.py: create requires bank + deducts matching balance; edit/delete restore & apply balance; reject negative balance on create and edit.
- core/tests/expenses/test_asset_expense_mirror_core.py, _endpoints.py, _isolation.py, _reversals.py: mirror create/update/delete, category/subcategory reuse, bank payment normalization, zero-amount not mirrored, mirrored expense cannot be edited/deleted via service or endpoints, mirroring never touches balance.

GAPS / INCONSISTENCIES observed:
- api.js does not explicitly add the X-CSRFToken header (frontend skill says POST/PUT/DELETE should); likely relies on cookie CSRF but unconfirmed.
- ExpenseListView.get computes total with float(e.amount_base) (expense_views.py:46) — float for money display, contrary to the 'always Decimal' guidance (display-only, low risk).
- In create_expense, if currency_id is set but the Currency row is missing, exchange_rate silently stays 1 (Currency.DoesNotExist: pass) rather than erroring — assumption: intended fallback.
- Balance check in create compares amount (in expense currency) against entry.amount (in entry currency) directly; correctness relies on the target entry being in the same currency (currency_id filter), which is enforced by _get_target_cash_balance_entry.
- I did not run tests; all statements are from reading the listed files.

## Work done

## Files changed (exact state)
- none

## Verification
Not applicable: no files were changed.

## Not run / open issues
- Browser E2E, real model quality and anything not listed above as PASSED were not verified by this run.

Tokens (as reported by the provider): in 190211, out 2356
