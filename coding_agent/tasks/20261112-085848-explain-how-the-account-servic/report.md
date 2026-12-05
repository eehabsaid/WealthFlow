# Task 20261112-085848-explain-how-the-account-servic
Goal: Explain how the account service validates ownership before any balance read or write.
Status: ANSWERED

## Answer (no file changes were made)
Ownership is enforced at two layers, both keyed on the `owner` FK (no staff/superuser bypass):

1. View layer (core/views/): every API view starts with `_api_auth_required(request)` (core/validators), then resolves the row with the helpers in core/validators/ownership.py — `_owned_object_or_404(model, pk, request)` / `_owned_queryset(model, request)` simply do `model.objects.filter(owner=request.user)` / `get_object_or_404(..., owner=request.user)`, so a foreign row 404s. Child rows use `_child_owned_*` with a parent_field lookup (e.g. `asset__owner`).

2. Service layer (core/services/expenses/expense_service.py): even if a view is bypassed, the service re-checks before any read or write:
   - `create_expense(data, owner)` verifies the referenced `Bank` and `ExpenseCategory` exist with `owner=owner` (`Bank.objects.filter(id=bank_id, owner=owner).exists()`), then creates the `Expense` with `owner=owner`.
   - `update_expense` / `delete_expense` load the row via `get_object_or_404(Expense, pk=expense_id, owner=owner)`, so a row not owned by the caller 404s before any mutation.
   - Balance writes go through `_apply_expense_balance_delta(..., owner=...)` → `_get_target_cash_balance_entry` in core/services/expenses/expense_balance_helpers.py, which opens the `BalanceEntry` with `select_for_update().filter(owner=owner, balance_type=CASH)` (plus bank/currency match), raising `matching_balance_entry_not_found` if none and `insufficient_balance` if the debit would go negative. The entry is then saved inside the same transaction as the expense change.

So the invariant is: every balance read/write path filters on `owner` at the queryset level (ownership helpers in views, explicit `owner=` filters in the service), and there is no code path that mutates a `BalanceEntry` without an owner-scoped lookup.

## Work done

## Files changed (exact state)
- none

## Verification
Not applicable: no files were changed.

## Not run / open issues
- Browser E2E, real model quality and anything not listed above as PASSED were not verified by this run.

Tokens (as reported by the provider): in 49580, out 1238
