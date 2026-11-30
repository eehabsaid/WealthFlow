"""Budgets, recurring transactions, and alerts.

Sibling files:
- budget_service.py: Budget CRUD + period-based spend computation against
  Expense.amount_base.
- recurring_service.py: RecurringTransaction CRUD + process_due(), which
  posts due occurrences as real Expense rows via ExpenseService.
- auto_post.py: optional per-user "post due recurring transactions at sign-in" (default off).
- alert_service.py: AlertService.get_alerts(), a live (non-persisted)
  read combining budget-threshold and recurring-due-date alerts.
- kpi_service.py: BudgetKpiService.get_kpis(), the Budgets page KPI counts.
- history_service.py: BudgetHistoryService, per-period limit and spent snapshots.
"""
from .budget_service import BudgetService
from .recurring_service import RecurringService
from .alert_service import AlertService
from .kpi_service import BudgetKpiService
from .history_service import BudgetHistoryService

__all__ = ["BudgetService", "RecurringService", "AlertService", "BudgetKpiService", "BudgetHistoryService"]
