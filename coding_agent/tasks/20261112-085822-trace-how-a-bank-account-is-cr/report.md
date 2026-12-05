# Task 20261112-085822-trace-how-a-bank-account-is-cr
Goal: Trace how a bank account is created and how its opening balance is recorded.
Status: ANSWERED

## Answer (no file changes were made)
Traced the flow — this is a question, no file changes needed.

**1. Bank account creation (the Bank record)**
- View: `core/views/settings/bank_views.py` → `BankListView.post` (line 29) parses the JSON body and calls `BankService.create_bank(data, request.user)`, returning the bank dict with 201.
- Service: `core/services/bank/bank_service.py` → `BankService.create_bank` (line 5) does a plain `Bank.objects.create(...)` with owner, name, account_number, card_id, swift_code, customer_id, customer_name, is_active, order. No balance is created here — a `Bank` is just metadata (`core/models/bank.py`, a simple model with no money fields).
- Deletion/update go through `BankService.delete_bank` / `update_bank` via `BankDetailView`.

**2. Opening balance recording (the BalanceEntry)**
- The opening balance is NOT created by the bank flow. It is a separate `BalanceEntry` row: view `core/views/balance/balance_account_views.py` → `BalanceListView.post` (line 66) requires `balance_type` + `title`, optionally validates `bank_id` belongs to the user (`get_object_or_404(Bank, pk=bank_id, owner=request.user)`), then calls `BalanceEntry.objects.create(owner, title, balance_type, bank_id, currency_id (default 1), purity, amount (default 0), notes)` and returns 201.
- Model: `core/models/balance/balance_entry.py` — `balance_type` choices cash/bank/gold/certificate, FK `bank` (SET_NULL), FK `currency`, `amount` Decimal(18,2), `entry_date` auto_now_add. So the "opening balance" is simply the initial `amount` on the BalanceEntry at creation time; there is no ledger/transaction entry for it.
- Later changes to the amount go through `BalanceDetailView.put` (direct setattr + save) or, for money movements, the expense helpers (`_apply_expense_balance_delta`) per the balance skill — but the initial value itself is just set at `BalanceEntry.objects.create` in the view.

**Key observations / caveats**
- `BalanceListView.post` bypasses the balance services and writes `BalanceEntry` directly with `.objects.create()`; the skill says money changes must go through the balance helpers, but that rule covers balance *movement*, not initial creation. No `amount_base` conversion is done at creation (the model here has no `amount_base` field despite the skill mentioning it — the skill's description is slightly ahead of this model).
- Bank and balance are two independent steps in the UI/API; a bank can exist with no balance (see `BankWithBalanceListView`, which filters banks that have an active non-gold/certificate BalanceEntry).

## Work done

## Files changed (exact state)
- none

## Verification
Not applicable: no files were changed.

## Not run / open issues
- Browser E2E, real model quality and anything not listed above as PASSED were not verified by this run.

Tokens (as reported by the provider): in 43046, out 1032
