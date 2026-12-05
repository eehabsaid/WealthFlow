# Task 20261119-073746-enhance-the-expenses-filter-be
Goal: Enhance the Expenses filter behavior:

**Dependent Category / Subcategory dropdowns**

1. When Category is set to "All Categories", show all available subcategories.
2. When a specific Category is selected, show only subcategories belonging to that category.
3. Update the Subcategory dropdown immediately when the Category selection changes, without reloading the page.
4. If the currently selected subcategory does not belong to the newly selected category, automatically reset it to "All Subcategories".
5. When Category returns to "All Categories", restore the complete subcategory list.
6. Preserve server-side filtering and validate that the selected subcategory belongs to the selected category.
7. Support all four languages and retain the existing UI design.

Do not modify expense creation, editing, deletion, balance logic, or expense mirroring. Keep the change minimal, test the behavior, and do not commit or push.
Status: COMPLETED

## Work done
- P1 Client: dependent subcategory dropdown + 1 more: done - Made the Expenses subcategory dropdown dependent on the category: added expenseSubsForCategory() and updateExpenseSubcategoryOptions() in static/js/expenses/filter_bar.js (rebuilds options, resets selection if it no longer applies, keeps the existing markup/i18n), and wired fCategory's onchange in static/js/expenses/dashboard.js to update the subcategory list before applying filters. Server-side, 

## Files changed (exact state)
- core/services/expenses/expense_filters.py: written
- core/tests/expenses/test_expense_search_filters.py: written
- static/js/expenses/dashboard.js: written
- static/js/expenses/filter_bar.js: written

## Verification
Overall: NOT VERIFIED - the final checks did not run (the task did not finish).
Last checks run (P1):
- django check: PASSED
- makemigrations --check: PASSED
- pyflakes: PASSED
- pytest (dev_agent): SKIPPED
- django tests: PASSED
- eslint: NOT RUN
- stylelint: SKIPPED
- htmlhint: SKIPPED
- prettier: NOT RUN
- test mapping: PASSED
- line limit (200): PASSED
- browser E2E: SKIPPED

## Not run / open issues
- Browser E2E, real model quality and anything not listed above as PASSED were not verified by this run.

Tokens (as reported by the provider): in 164841, out 4256

## Agent's own summary (unverified claims)
- Made the Expenses subcategory dropdown dependent on the category: added expenseSubsForCategory() and updateExpenseSubcategoryOptions() in static/js/expenses/filter_bar.js (rebuilds options, resets selection if it no longer applies, keeps the existing markup/i18n), and wired fCategory's onchange in static/js/expenses/dashboard.js to update the subcategory list before applying filters. Server-side, apply_expense_filters in core/services/expenses/expense_filters.py now validates that a selected sub
