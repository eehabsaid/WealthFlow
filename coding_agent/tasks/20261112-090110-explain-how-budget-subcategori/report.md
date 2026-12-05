# Task 20261112-090110-explain-how-budget-subcategori
Goal: Explain how budget subcategories relate to expense subcategories in the live code.
Status: ANSWERED

## Answer (no file changes were made)
In the live code, budgets do NOT relate to expense subcategories at all. The `Budget` model (`core/models/budget.py`, lines 18–43) links only to an `ExpenseCategory` via a nullable FK (`category = ForeignKey('ExpenseCategory', null=True)` — null means an overall budget across all categories). There is no `subcategory` field on `Budget`. The only subcategory connection in that file is on the separate `RecurringTransaction` model (lines 88–90), which has a nullable `subcategory` FK to `ExpenseSubcategory` used when a recurring bill auto-posts an `Expense` row. `ExpenseSubcategory` itself (`core/models/expenses.py`, line 39) hangs off `ExpenseCategory` (`category` FK, `unique_together = ['category','name']`), so the hierarchy is Category -> Subcategory, while Budgets attach at the Category level (or none). Consequence: budget spend tracking is per-category (or global) and cannot be scoped to a specific subcategory.

## Work done

## Files changed (exact state)
- none

## Verification
Not applicable: no files were changed.

## Not run / open issues
- Browser E2E, real model quality and anything not listed above as PASSED were not verified by this run.

Tokens (as reported by the provider): in 20455, out 523
