# Task 20261119-073416-small-ui-bug-found-during-manu
Goal: Small UI bug found during manual testing.

On the Expenses page, the matching-count label displays `{0} matching expenses` literally instead of replacing `{0}` with the actual number.

Fix this properly:
1. Inspect the existing i18n translation and placeholder-interpolation mechanism.
2. Follow the existing WealthFlow convention; do not introduce a separate translation mechanism.
3. Ensure the matching expense count is dynamically displayed in all four languages (English, Arabic, French, German).
4. Test with zero, one, and multiple matching expenses.
5. Preserve the current working filters and layout.

Keep the change minimal and do not modify unrelated functionality or commit/push.
Status: COMPLETED

## Work done
- P1 Interpolate {0} in updateExpenseMatchCount: done - In static/js/expenses/filter_bar.js, updateExpenseMatchCount now fetches the translation via t('matching_expenses') and replaces the {0} placeholder with the count, matching the existing i18n strings in en/ar/fr/de which all use {0}. Did not run any tests or verify in a browser.

## Files changed (exact state)
- static/js/expenses/filter_bar.js: written

## Verification
Overall: NOT VERIFIED - the final checks did not run (the task did not finish).
Last checks run (P1):
- django check: PASSED
- makemigrations --check: SKIPPED
- pyflakes: SKIPPED
- pytest (dev_agent): SKIPPED
- django tests: SKIPPED
- eslint: NOT RUN
- stylelint: SKIPPED
- htmlhint: SKIPPED
- prettier: NOT RUN
- line limit (200): PASSED
- browser E2E: SKIPPED

## Not run / open issues
- Browser E2E, real model quality and anything not listed above as PASSED were not verified by this run.

Tokens (as reported by the provider): in 101053, out 1828

## Agent's own summary (unverified claims)
- In static/js/expenses/filter_bar.js, updateExpenseMatchCount now fetches the translation via t('matching_expenses') and replaces the {0} placeholder with the count, matching the existing i18n strings in en/ar/fr/de which all use {0}. Did not run any tests or verify in a browser.
