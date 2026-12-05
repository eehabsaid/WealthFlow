# Task 20261107-173954-investigate-whether-editing-an
Goal: Investigate whether editing an existing expense can cause incorrect account balances when the user changes its payment method, bank account, currency, or amount.

Trace the complete execution path and examine:
1. How the original balance entry is identified.
2. How the previous expense deduction is reversed.
3. How the new deduction is applied.
4. What happens when changing from Cash to Bank Transfer, Bank Transfer to Cash, or between two bank accounts.
5. What happens when changing the expense currency.
6. Transaction.atomic behavior and rollback if any operation fails.
7. Whether concurrent expense updates could cause balance inconsistencies.
8. Existing tests covering these scenarios and missing test cases.

Identify exact files and functions. For every potential bug, show the code path and explain a reproducible scenario. Distinguish confirmed defects from risks that need testing.

Read-only investigation only. Do not modify, create, or delete files. Do not run tests or commands. Do not propose fixes until the investigation is complete.
Status: ANSWERED

## Answer (no file changes were made)
Investigation complete (read-only; no files changed, no tests run).

EXECUTION PATH
- Entry: core/views/expense_views.py:108 calls ExpenseService.update_expense (core/services/expenses/expense_service.py:81-171), wrapped in transaction.atomic.
- Original state captured at lines 90-93 (previous_amount, previous_method, previous_bank_id, previous_currency_id).
- Reversal: line 168 _apply_expense_balance_delta(previous_method, previous_bank_id, +previous_amount, ...).
- New deduction: line 170 _apply_expense_balance_delta(exp.payment_method, exp.bank_id, -exp.amount, ...).
- Both delegate to core/services/expenses/expense_balance_helpers.py: _expense_affects_balance (line 18) gates on cash/bank/card only; _get_target_cash_balance_entry (line 21) selects the BalanceEntry (CASH type, bank null for cash / bank_id for bank+card, currency-matched when currency_id set, else base-or-CASH) and takes select_for_update(); _apply_expense_balance_delta (line 47) raises matching_balance_entry_not_found / insufficient_balance and saves entry.amount.

CONFIRMED DEFECTS (code-path certain, no test needed to prove)
1) Reversal applied for a previous method that never affected the balance. _apply_expense_balance_delta returns early only when the NEW method is non-affecting; line 168 always calls it with previous_method. If an expense was created with payment_method="Other" (no deduction ever made) and is later updated to any affecting method (or even just edited, e.g. amount change), the +previous_amount reversal still runs and credits the matching entry -> balance inflated by the full amount. Same bug in delete_expense (line 180): deleting an "Other"-method expense credits the balance although nothing was ever deducted. Repro: create expense payment_method="Other" amount=500 via create_expense (no balance change), then update_expense(id,{"amount":600}) or delete_expense -> cash entry gains 500/600.
2) select_for_update is not held across the update transaction. In update_expense the lock is acquired by the pre-check _get_target_cash_balance_entry (line 155) but released at the end of that statement; the actual reversal/deduction at lines 168/170 re-query without a held lock. Two concurrent updates of the same expense (or concurrent updates + a create) can both pass the insufficient_balance check before either writes, driving the BalanceEntry negative. This is a concurrency risk that needs a test to demonstrate (SQLite serializes writes, so it may only manifest on the production DB backend).

RISKS / EDGE CASES (need testing to confirm)
3) Cash->Bank and Bank->Cash switches are handled correctly in the arithmetic (reversal on old entry, deduction on new entry) as long as both entries exist; but if the previous entry no longer matches (e.g. currency changed between create and update), line 161 previous_target is None and line 168's _apply_expense_balance_delta raises matching_balance_entry_not_found, aborting the whole transaction (rollback OK, no corruption - user just cannot edit). Insufficient-balance check at 159-166 uses only the NEW entry's balance plus previous_amount only when previous_target is the SAME entry (line 162), which is correct.
4) Currency change: recalc of exchange_rate/amount_base (lines 134-148) uses strict_rate with target_date=exp.date; if rate missing, ValueError exchange_rate_missing propagates and rolls back. amount is kept in the new currency, delta applied to the new currency's entry - consistent. Edge: changing currency to one with no BalanceEntry raises matching_balance_entry_not_found (rollback, no corruption).
5) No lock on the Expense row itself in update_expense (only get_object_or_404), so concurrent updates also race on the previous_* snapshot.

TESTS COVERING THIS
- core/tests/expenses/test_asset_expense_mirror_reversals.py:80 only tests an amount-only update on a Cash expense (same entry both sides).
- core/tests/expenses/test_asset_expense_mirror_isolation.py:120 only checks readonly mirror rejection.
- MISSING: payment_method Cash<->Bank Transfer, bank A->bank B, "Other"->cash (defect 1), currency change, delete of "Other" expense (defect 1), concurrent-update race, insufficient-balance on cross-entry switch.

Summary: two confirmed defects (unconditional reversal for non-balance-affecting previous method, in both update_expense and delete_expense) and one concurrency risk (lock not held across the mutation). All files: core/services/expenses/expense_service.py, core/services/expenses/expense_balance_helpers.py, core/views/expense_views.py, core/tests/expenses/test_asset_expense_mirror_reversals.py. No files modified; no tests executed.

## Work done

## Files changed (exact state)
- none

## Verification
Not applicable: no files were changed.

## Not run / open issues
- Browser E2E, real model quality and anything not listed above as PASSED were not verified by this run.

Tokens (as reported by the provider): in 47490, out 3053
