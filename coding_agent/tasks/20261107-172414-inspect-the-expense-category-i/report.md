# Task 20261107-172414-inspect-the-expense-category-i
Goal: Inspect the expense category implementation. Explain its models, API endpoints, and frontend integration. Do not modify any files.
Status: ANSWERED

## Answer (no file changes were made)
Expense category implementation (read-only inspection, no files changed):

MODELS (core/models/expenses.py, 181 lines):
- ExpenseCategory: owner (FK user, nullable, related_name expense_categories), name (100), icon (default 💰), color_hex (default #0d6efd), order, created_at. Meta: ordering [order, name], unique_together (owner, name). Helpers: _default_currency_code() (pulls user base currency), to_dict(), __str__.
- ExpenseSubcategory: category (FK ExpenseCategory, CASCADE, related_name subcategories), name, order, created_at. Meta: ordering [order, name], unique_together (category, name). to_dict() includes category id/name/icon/color.
- Expense (related): owner, date/year/month, category (SET_NULL, related_name expenses), subcategory (SET_NULL), description, amount, exchange_rate, amount_base, currency, bank, payment_method (Cash/Card/Bank Transfer/Other), notes, timestamps, and source_type/source_id for read-only fixed-asset mirrors (is_readonly_mirror property, unique mirror constraint).

API ENDPOINTS (core/views/expense_category_views.py, routed in core/urls/financial_core_urls.py):
- GET  /api/expense-categories/ — ExpenseCategoryListView.get: lists owner's categories, each with nested subcategories array.
- POST /api/expense-categories/ — ExpenseCategoryListView.post: creates category (name required; icon/color_hex/order optional).
- PUT  /api/expense-categories/<pk>/ — ExpenseCategoryDetailView.put: updates name/icon/color_hex/order (ownership checked via _owned_object_or_404).
- DELETE /api/expense-categories/<pk>/ — ExpenseCategoryDetailView.delete: deletes category (cascades subcategories).
- POST /api/expense-subcategories/ — ExpenseSubcategoryListView.post: creates subcategory under an owned category (category_id required).
- PUT  /api/expense-subcategories/<pk>/ — ExpenseSubcategoryDetailView.put: updates name/order.
- DELETE /api/expense-subcategories/<pk>/ — ExpenseSubcategoryDetailView.delete.
All views start with _api_auth_required(request) and use parse_json_body; ownership enforced with _owned_object_or_404 / _child_owned_object_or_404 (parent_field=category).

FRONTEND INTEGRATION (static/js/expenses/):
- api.js: central fetch wrappers — save/delete expense via /api/expenses/[id]/, save/delete category via /api/expense-categories/[id]/, create/update/delete subcategory via /api/expense-subcategories/[id]/. Uses t() i18n fallbacks for error messages.
- categories.js: category management UI; fetches /api/expense-categories/ and renders the page (title via data-i18n=expense_categories).
- dashboard.js: loads /api/expenses/?year=&month= plus /api/expense-categories/ for the expense dashboard/KPIs and table (expenseTableWrap).
- filters.js: builds /api/expenses/? filter URLs for the table.
- modal.js: add/edit expense modal fetching /api/expenses/? for category options.
- index.js: thin aggregator exporting window.* functions; must stay the last expenses/*.js script tag. Per the frontend skill, scripts load in order from templates/partials/scripts and any changed JS file needs its ?v= cache-buster bumped.

Related: categories are seeded by core/services/onboarding/default_categories.py (seed_default_expense_categories); expenses themselves are written only through ExpenseService (core/services/expenses/expense_service.py), not the category views.

## Work done

## Files changed (exact state)
- none

## Verification
Not applicable: no files were changed.

## Not run / open issues
- Browser E2E, real model quality and anything not listed above as PASSED were not verified by this run.

Tokens (as reported by the provider): in 31182, out 1019
