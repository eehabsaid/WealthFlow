# Task 20261112-090010-explain-how-an-income-adjustme
Goal: Explain how an income adjustment is applied and how it differs from a regular salary entry.
Status: ANSWERED

## Answer (no file changes were made)
An income adjustment is a manual, single-month extra-income entry stored in `MonthlyIncomeAdjustment` (core/models/income_adjustment.py): one row per (owner, year, month) — enforced by the `uniq_income_adjustment_month` constraint — with a single `amount` Decimal (14,2). It is written through `MonthlyIncomeAdjustmentView` (core/views/income_adjustment_views.py): GET reads the row for a period, PUT validates year/month and a non-negative Decimal amount, then `update_or_create`s the single row. It is applied in reporting via `manual_income()` in core/services/reports/income_summary_service.py, which sums adjustment amounts for the owner's month(s) and adds them as `manual_income`/`extra` on top of computed income (salary + certificate interest + rental) in `total_income`. Key differences from a regular salary entry (`SalaryEntry`, core/models/salary.py): (1) Ownership — the adjustment belongs directly to the `owner` user, while a salary entry belongs to a `company` (ownership inherited via `company__owner`); (2) Shape — an adjustment is one flat `amount` per month, whereas a salary entry tracks `expected`, `paid`, `bonus`, `notes`, with `remaining = max(0, expected - paid)`; (3) Semantics — salary is recurring employer income aggregated by summing `paid` across a company's entries, while the adjustment is a one-off manual correction/extra added on top of that computed income; (4) No currency/bank fields — adjustments are a plain amount, unlike `PerDiem` which carries currency, `amount_base`, and bank. Note: I answered from reading the model, view, and income-summary service; I did not run tests or check other report consumers.

## Work done

## Files changed (exact state)
- none

## Verification
Not applicable: no files were changed.

## Not run / open issues
- Browser E2E, real model quality and anything not listed above as PASSED were not verified by this run.

Tokens (as reported by the provider): in 31802, out 685
