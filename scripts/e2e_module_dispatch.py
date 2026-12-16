"""
Module-name -> test-function dispatch table for the human QA E2E suite
entrypoint.

Split out of the former monolithic scripts/test_ui_human_full_e2e.py
(200-line rule). Kept as a flat sibling file, imported with a bare
`import` (no `scripts.` prefix) since test_ui_human_full_e2e.py is
invoked directly (`python scripts/test_ui_human_full_e2e.py`), which
puts the scripts/ directory itself on sys.path rather than the repo
root.
"""

from tests.modules.authentication import test_authentication_module
from tests.modules.dashboard import test_dashboard_module
from tests.modules.balance import test_balance_module
from tests.modules.salary import test_salary_module
from tests.modules.expenses import test_expenses_module
from tests.modules.certificates import test_certificates_module
from tests.modules.fixed_assets import test_fixed_assets_module
from tests.modules.reports import test_reports_module
from tests.modules.reminders import test_reminders_module
from tests.modules.budgets import test_budgets_module
from tests.modules.import_data import test_import_data_module
from tests.modules.financial_advisor import test_financial_advisor_module
from tests.modules.ai import test_ai_module
from tests.modules.settings import test_settings_module
from tests.modules.translations import test_translations_module
from tests.modules.billing import test_billing_module
from tests.modules.pwa import test_pwa_module
from tests.modules.gold_feed import test_gold_feed_module
from tests.modules.gulf_market import test_gulf_market_module
from tests.modules.legal import test_legal_module
from tests.modules.account_deletion import test_account_deletion_module
from tests.modules.recurring_auto_post import test_recurring_auto_post_module
from tests.modules.owner_setup import test_owner_setup_module
from tests.modules.design_system import test_design_system_module
from tests.modules.arabic_digits import test_arabic_digits_module
from tests.modules.commitments_calendar import test_commitments_calendar_module
from tests.modules.permission_matrix import test_permission_matrix_module
from tests.human import test_human_journey

MODULE_DISPATCH = {
    "auth": test_authentication_module,
    "dashboard": test_dashboard_module,
    "ai": test_ai_module,
    "balance": test_balance_module,
    "salary": test_salary_module,
    "certificates": test_certificates_module,
    "fixed_assets": test_fixed_assets_module,
    "expenses": test_expenses_module,
    "budgets": test_budgets_module,
    "import_data": test_import_data_module,
    "reports": test_reports_module,
    "reminders": test_reminders_module,
    "financial_advisor": test_financial_advisor_module,
    "settings": test_settings_module,
    "translations": test_translations_module,
    "billing": test_billing_module,
    "pwa": test_pwa_module,
    "gulf_market": test_gulf_market_module,
    "gold_feed": test_gold_feed_module,
    "legal": test_legal_module,
    "account_deletion": test_account_deletion_module,
    "recurring_auto_post": test_recurring_auto_post_module,
    "owner_setup": test_owner_setup_module,
    "design_system": test_design_system_module,
    "arabic_digits": test_arabic_digits_module,
    "commitments_calendar": test_commitments_calendar_module,
    "permission_matrix": test_permission_matrix_module,
    "human": test_human_journey,
}


def run_module(mod, ctx, reporter, screenshot_logger):
    MODULE_DISPATCH[mod](ctx, reporter, screenshot_logger)
