# Task 20261112-090125-explain-what-happens-to-a-budg
Goal: Explain what happens to a budget when its linked expense category is deleted.
Status: ANSWERED

## Answer (no file changes were made)
When an expense category is deleted, any Budget linked to it is deleted too. The Budget model (core/models/budget.py, lines 27-30) declares its category link as `models.ForeignKey("ExpenseCategory", on_delete=models.CASCADE, null=True, ...)` — so Django's cascade delete removes all Budget rows pointing at that category the moment the category is deleted. The delete path is simple: `ExpenseCategoryListView.delete` in core/views/expense_category_views.py (lines 50-56) just calls `cat.delete()` after an ownership check, with no special handling to preserve or detach budgets. Note the contrast: `RecurringTransaction.category` in the same file uses `on_delete=models.SET_NULL`, so recurring transactions keep existing with a null category, but budgets do not — they are removed. Also, subcategories of the deleted category cascade via `ExpenseSubcategory.category` (core/models/expenses.py, line 41, CASCADE). I verified this by reading the model and view code; I did not run any tests.

## Work done

## Files changed (exact state)
- none

## Verification
Not applicable: no files were changed.

## Not run / open issues
- Browser E2E, real model quality and anything not listed above as PASSED were not verified by this run.

Tokens (as reported by the provider): in 38306, out 764
