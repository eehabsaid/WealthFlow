# Task 20261105-111749-investigate-how-wealthflow-cal
Goal: Investigate how WealthFlow calculates account balances. Identify the models, services, and functions responsible for applying and reversing balance changes. Explain the calculation flow and list the files involved. Do not modify anything. Do not propose changes to protected financial logic.
Status: ANSWERED

## Answer (no file changes were made)
WealthFlow balance calculation flow:

MODEL (ledger): core/models/balance/balance_entry.py — `BalanceEntry` is the single source of truth for an account balance: owner, title, `balance_type` (cash/bank/gold/certificate), bank, currency, `amount` (DecimalField 18,2). All balance mutations change this row's `amount`.

APPLY/REVERSE LOGIC (lives on the transaction models, each method is `@transaction.atomic`):
- core/models/balance/balance_transfer.py — `BalanceTransfer.apply_transfer()` / `reverse_transfer()` move `amount` (+`fee` off the source) between two `BalanceEntry` rows; `_get_or_create_balance_entry()` auto-creates a missing entry; raises `insufficient_balance`.
- core/models/balance/bank_interest.py — `BankInterest.apply_interest()` / `reverse_interest()` credit/debit one entry.
- core/models/balance/currency_exchange.py — `CurrencyExchange.apply_exchange()` / `reverse_exchange(user, is_edit)` debit one entry, credit another, uses `select_for_update()` row locks, validates same-balance/amounts, sets ACTIVE/REVERSED/EDITED status.
- core/models/balance/card_renewal_fee.py and credit_card_payment.py follow the same apply/reverse pattern.

EXPENSES PATH: core/services/expenses/expense_balance_helpers.py — `_apply_expense_balance_delta(payment_method, bank_id, amount_delta, owner, currency_id)` finds the matching cash/bank entry via `_get_target_cash_balance_entry()` (select_for_update), raises `matching_balance_entry_not_found` / `insufficient_balance`, and updates `amount` with a Decimal delta. Called from core/services/expenses/expense_service.py: `create_expense` applies `-amount` (line 78); `update_expense` reverses the old delta then applies the new one (lines 168-170); `delete_expense` reverses `+amount` (line 180).

VIEWS (thin, call the model methods): core/views/balance/balance_transfer_views.py, bank_interest_views.py, currency_exchange_crud_views.py.

NET WORTH (read-only aggregation): core/services/balance/net_worth_calculations.py (pure helpers `converted_base`, `gold_trend_change`) and the `core/services/balance/net_worth_service/` package (`NetWorthService` mixins: data_access.py, balance_entries.py, portfolio.py, certificate/*, gold/*) sum `BalanceEntry.amount` across entries and convert to base currency for display. These are financial calculations — do not change without approval.

Files involved: core/models/balance/{__init__,balance_entry,balance_transfer,bank_interest,currency_exchange,card_renewal_fee,credit_card_payment}.py, core/services/expenses/{expense_balance_helpers,expense_service}.py, core/views/balance/{balance_transfer_views,bank_interest_views,currency_exchange_crud_views}.py, core/services/balance/net_worth_calculations.py, core/services/balance/net_worth_service/*.py. Tests: core/tests/balance/.

No files were modified. I did not run the test suite or verify behavior at runtime.

## Work done

## Files changed (exact state)
- none

## Verification
Overall: NOT VERIFIED - the final checks did not run (the task did not finish).

## Not run / open issues
- Browser E2E, real model quality and anything not listed above as PASSED were not verified by this run.

Tokens (as reported by the provider): in 77908, out 1394
