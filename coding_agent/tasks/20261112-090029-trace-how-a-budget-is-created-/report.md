# Task 20261112-090029-trace-how-a-budget-is-created-
Goal: Trace how a budget is created and linked to an expense category.
Status: ANSWERED

## Answer (no file changes were made)
A budget is created and linked to an expense category through three layers:

1. View (core/views/budget_views.py) — `BudgetListView.post` authenticates the request (`_api_auth_required`), parses the JSON body (`parse_json_body`), and calls `BudgetService.create_budget(data, request.user)`. A `ValueError` with code `exchange_rate_missing` is mapped to a 400 JSON error; otherwise the new budget is returned via `budget.to_dict()` with status 201.

2. Service (core/services/budgets/budget_service.py) — `BudgetService.create_budget(data, owner)` is `@transaction.atomic`. It reads `name`, `category_id`, `period`, `amount`, `currency_id`, `alert_threshold_percent`, `is_active` from the payload. If a `currency_id` is given, it loads the `Currency` row and converts the amount to the owner's base currency using `CurrencyConversionService.strict_rate(curr.code, get_user_base_code(owner))`, storing both `amount` (original) and `amount_base` (converted). Then it calls `Budget.objects.create(...)` passing `category_id=data.get("category_id")` — this is the link to the expense category (a nullable FK to `ExpenseCategory`).

3. Model (core/models/budget.py) — `Budget` has `owner` (FK to the auth user, CASCADE), `name`, `category` (FK to `ExpenseCategory`, CASCADE, null=True so null = overall budget across all categories, related_name="budgets"), `period` (weekly/monthly/yearly), `amount`, `currency` (FK, SET_NULL), `amount_base`, `alert_threshold_percent` (default 80), `is_active`, and timestamps. `to_dict()` includes `category_id`/`category_name`/`category_icon` and, when given `spent_base`, computes `remaining_base` and `percent_used`.

The link is enforced at the DB level by the `category` FK; spend against it is computed in `BudgetService.compute_spent`, which filters `Expense` rows by `owner`, period range, and `category_id=budget.category_id` (when set) and sums `amount_base` — so budgets and expenses always compare in the owner's base currency.

## Work done

## Files changed (exact state)
- none

## Verification
Not applicable: no files were changed.

## Not run / open issues
- Browser E2E, real model quality and anything not listed above as PASSED were not verified by this run.

Tokens (as reported by the provider): in 23505, out 698
