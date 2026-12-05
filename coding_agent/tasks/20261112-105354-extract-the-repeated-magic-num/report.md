# Task 20261112-105354-extract-the-repeated-magic-num
Goal: Extract the repeated magic number 180 in portfolio_optimizer_service/expense_income.py into a named constant.
Status: COMPLETED

## Work done
- P1 Add constant and use it in _month_expense_baseline: done - Added EXPENSE_BASELINE_DAYS = 180 constant in expense_income.py and used it in _month_expense_baseline. Tests passed (45).

## Files changed (exact state)
- core/services/financial_advisor/portfolio_optimizer_service/expense_income.py: written

## Verification
Overall: VERIFIED
Checks: 6 passed, 0 failed, 5 skipped, 0 not run
Automated tests: pytest (dev_agent) SKIPPED; django tests PASSED
Browser E2E: NOT PERFORMED (no UI files changed, so it was not required)
- django check: PASSED
- makemigrations --check: PASSED
- pyflakes: PASSED
- pytest (dev_agent): SKIPPED - no changed file belongs to a pytest area
- django tests: PASSED
- eslint: SKIPPED - no matching files changed
- stylelint: SKIPPED - no matching files changed
- htmlhint: SKIPPED - no matching files changed
- prettier: SKIPPED - no matching files changed
- test mapping: PASSED - all 1 changed Python file(s) map to a test area
- line limit (200): PASSED

## Not run / open issues
- Browser E2E, real model quality and anything not listed above as PASSED were not verified by this run.

Tokens (as reported by the provider): in 16574, out 740

## Agent's own summary (unverified claims)
- Added EXPENSE_BASELINE_DAYS = 180 constant in expense_income.py and used it in _month_expense_baseline. Tests passed (45).
