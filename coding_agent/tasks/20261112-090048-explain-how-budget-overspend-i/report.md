# Task 20261112-090048-explain-how-budget-overspend-i
Goal: Explain how budget overspend is detected and surfaced to the user.
Status: ANSWERED

## Answer (no file changes were made)
Budget overspend is detected on demand (not persisted) and surfaced through a JSON alerts endpoint.

**Detection** — `core/services/budgets/alert_service.py` (`AlertService.get_alerts(owner, ref_date)`):
1. For each active `Budget` of the owner, it calls `BudgetService.compute_spent(budget, ref_date)` (`core/services/budgets/budget_service.py`), which sums `Expense.amount_base` (already converted to the owner's base currency at save time) over the budget's period window (`period_range`: weekly = Monday–Sunday, monthly = calendar month, yearly = calendar year), filtered to the budget's category if set.
2. It computes `percent = spent / budget.amount_base * 100` and classifies:
   - `percent >= 100` → alert type `budget_exceeded` (overspend), with `budget_id`, `budget_name`, `percent_used`.
   - `percent >= budget.alert_threshold_percent` (default 80) → `budget_threshold` alert, including the `threshold` value.
   - Budgets with `amount_base <= 0` are skipped.
   It also appends `recurring_due_soon` (next 3 days) and `recurring_overdue` alerts.

**Surfacing to the user**:
- API: `BudgetAlertsView` in `core/views/budget_views.py` (`GET`, auth via `_api_auth_required`) returns `{"alerts": [...]}` — the SPA renders this under the i18n "Alerts" (`budget_alerts`) section.
- The budget list itself also shows spend: `BudgetService.list_with_spend` calls `budget.to_dict(spent_base=...)`, which adds `spent_base`, `remaining_base` (limit − spent, negative when overspent) and `percent_used` to each budget for the UI.
- AI insights also consume the same source: `core/ai_pack/insights/__init__.py` iterates `AlertService.get_alerts(user, today)` to mention budget issues in generated insights.

Key design note (from the module docstring): alerts are deliberately a live read of current state, not a fired/acknowledged notification log, so nothing goes stale. Tests live in `core/tests/budgets/test_alert_service.py`.

## Work done

## Files changed (exact state)
- none

## Verification
Not applicable: no files were changed.

## Not run / open issues
- Browser E2E, real model quality and anything not listed above as PASSED were not verified by this run.

Tokens (as reported by the provider): in 41280, out 865
