# Task 20261112-105858-improve-the-error-message-retu
Goal: Improve the error message returned when MonthlyIncomeAdjustmentView receives a negative amount.
Status: COMPLETED

## Work done
- P1 Improve negative-amount error message in view + 1 more: done - In core/views/income_adjustment_views.py, split the negative-amount case out of the generic range check in MonthlyIncomeAdjustmentView.put: a negative amount now returns 400 with "amount must be non-negative", while non-finite or >=10^12 amounts keep "amount out of range". Updated test_validation_and_auth in core/tests/expenses/test_monthly_income.py to assert the new message for amount=-5. Ran co

## Files changed (exact state)
- core/tests/expenses/test_monthly_income.py: written
- core/views/income_adjustment_views.py: written

## Verification
Overall: NOT VERIFIED (some checks did not run)
Checks: 4 passed, 0 failed, 5 skipped, 2 not run
Automated tests: pytest (dev_agent) SKIPPED; django tests NOT RUN
Browser E2E: NOT PERFORMED (no UI files changed, so it was not required)
- django check: PASSED
- makemigrations --check: PASSED
- pyflakes: PASSED
- pytest (dev_agent): SKIPPED - no changed file belongs to a pytest area
- django tests: NOT RUN - no test module is mapped to the changed files (test_areas in config.json)
- eslint: SKIPPED - no matching files changed
- stylelint: SKIPPED - no matching files changed
- htmlhint: SKIPPED - no matching files changed
- prettier: SKIPPED - no matching files changed
- test mapping: NOT RUN - 1 changed Python file(s) have NO test mapping, so no automated test covers them: core/views/income_adjustment_views.py (add them to test_areas / pytest_areas in
- line limit (200): PASSED

## Not run / open issues
- NOT RUN: django tests - no test module is mapped to the changed files (test_areas in config.json)
- NOT RUN: test mapping - 1 changed Python file(s) have NO test mapping, so no automated test covers them: core/views/income_adjustment_views.py (add them to test_areas / pytest_areas in coding_agent/config.json, or test them 
- Browser E2E, real model quality and anything not listed above as PASSED were not verified by this run.

Tokens (as reported by the provider): in 51593, out 1388

## Agent's own summary (unverified claims)
- In core/views/income_adjustment_views.py, split the negative-amount case out of the generic range check in MonthlyIncomeAdjustmentView.put: a negative amount now returns 400 with "amount must be non-negative", while non-finite or >=10^12 amounts keep "amount out of range". Updated test_validation_and_auth in core/tests/expenses/test_monthly_income.py to assert the new message for amount=-5. Ran core.tests.expenses.test_monthly_income: 14 tests passed. Did not check other test modules or frontend
