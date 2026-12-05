# Task 20261112-090525-explain-how-deleting-a-bank-ac
Goal: Explain how deleting a bank account affects linked certificates and balances.
Status: ANSWERED

## Answer (no file changes were made)
Deleting a bank account (via BankService.delete_bank, core/services/bank/bank_service.py) just calls bank.delete() on the Bank row (core/models/bank.py). The effects on linked rows are determined entirely by the FK on_delete rules:

1. Certificates (core/models/certificate/bank_certificate.py, BankCertificate.bank): the FK is on_delete=models.SET_NULL, null=True. So deleting a bank does NOT delete or block its certificates — each certificate survives with bank_id set to NULL. Their amount, interest_rate, interest_value, status, expiry and interest-posting history are untouched. Serialization degrades gracefully: to_dict() renders bank_name as "" and __str__ falls back to "Unknown Bank". Ordering by bank__name simply treats the NULL bank as last/blank.

2. Balances (core/models/balance/balance_entry.py, BalanceEntry.bank): same on_delete=models.SET_NULL, null=True. So balance entries (cash/bank/gold/certificate types) are not deleted and their Decimal amounts are unchanged; they just lose their bank reference. Consequences: any flow that matches an expense/income to a bank (e.g. expense_balance_helpers._apply_expense_balance_delta) can no longer find a matching bank entry for that bank, which surfaces as matching_balance_entry_not_found rather than data loss. Net-worth totals (core/services/balance/net_worth_calculations.py) keep counting those entries because they sum BalanceEntry rows, not bank rows.

3. What does cascade: only rows that FK to Bank with CASCADE would be removed — none of the certificate or balance models do, so no financial data is destroyed by a bank deletion. (The unrelated account-deletion path in core/services/account/deletion.py is about deleting the whole user, not a bank.)

In short: bank deletion is a soft detach — certificates and balances remain intact but become bank-less (bank_id NULL), and anything that needs to match operations against that specific bank will start failing with 'matching balance entry not found' style errors instead of silently misattributing money.

Note: I verified the FK definitions and serialization fallbacks by reading the models; I did not run the test suite, so runtime behavior (e.g. which views list bank-less certificates) is inferred from the code, not exercised.

## Work done

## Files changed (exact state)
- none

## Verification
Not applicable: no files were changed.

## Not run / open issues
- Browser E2E, real model quality and anything not listed above as PASSED were not verified by this run.

Tokens (as reported by the provider): in 30396, out 882
