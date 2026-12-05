# Task 20261112-085949-explain-how-salary-income-is-r
Goal: Explain how salary income is recorded and how it affects the cash balance.
Status: ANSWERED

## Answer (no file changes were made)
Salary income is recorded through the `SalaryEntry` model (`core/models/salary.py`), which stores, per company and per month (unique together), the `expected` amount, the `paid` amount, and a `bonus`. Entries are owned indirectly via `company__owner`.

Recording flow (`core/services/salary/salary_service.py`):
1. `generate_current_month_salaries(owner, company_id)` creates a `SalaryEntry` for each active company for the current month, seeding `expected` from `company.current_salary_amount` with `paid=0`. It skips months that already have an entry.
2. `mark_salary_paid(salary_id, mark_paid, owner)` is the key action that touches the cash/bank balance. Ownership is enforced by filtering `company__owner=owner`. It resolves the salary currency from `company.current_salary_currency` (falling back to the user's base currency). When marking paid (and `paid` was 0), it sets `salary.paid = salary.expected` and, if the company has a `default_bank`, it finds or creates a `BalanceEntry` for that owner/bank/currency (type CASH) and increments `amount` by the expected salary using `F('amount') + salary.expected` inside a `transaction.atomic` block. Reversing the payment sets `paid` back to 0 and decrements the matching `BalanceEntry.amount` by the reversed amount.
3. `update_salary` and the delete path similarly adjust the matching `BalanceEntry` when the paid amount changes, keeping the balance in sync.

Effect on cash balance: the salary does not create a new balance row on its own — it credits the existing `BalanceEntry` for the company's default bank in the salary's currency (creating one at 0.00 if none exists), so the user's cash/bank balance increases by the paid amount when marked paid and decreases again when the payment is reversed or the entry is deleted. `get_current_monthly_salary` is a read-only resolver used by dashboards/analytics to surface the active monthly salary (paid entry for the month, else the active company's latest paid/expected entry, else the company's configured amount, else 0).

Note: this salary path updates `BalanceEntry` directly (via `F()` expressions / `.update()` / `.save()`) rather than going through the expense balance helpers, and it uses `float` in the `remaining` property and `get_current_monthly_salary` — both worth flagging given the project's Decimal-only rule, but that is the current behavior.

## Work done

## Files changed (exact state)
- none

## Verification
Not applicable: no files were changed.

## Not run / open issues
- Browser E2E, real model quality and anything not listed above as PASSED were not verified by this run.

Tokens (as reported by the provider): in 21196, out 727
