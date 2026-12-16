"""
The one list of E2E modules, in sidebar order, plus the pieces the human journey is split into.

Kept free of Playwright/Django imports so scripts/run_full_e2e.py (the parallel scheduler) can read it
without loading any test code. To add a new module: add its name here and its test function to
MODULE_DISPATCH in scripts/e2e_module_dispatch.py. The scheduler picks it up with no other change.
"""

FULL_RUN_ORDER = [
    "auth", "dashboard", "ai", "balance", "salary", "certificates",
    "fixed_assets", "expenses", "budgets", "import_data", "reports", "reminders",
    "financial_advisor", "settings", "translations", "billing", "pwa", "gulf_market", "gold_feed", "legal",
    "account_deletion", "recurring_auto_post", "owner_setup", "design_system", "arabic_digits",
    "commitments_calendar", "permission_matrix", "human",
]

# The human journey = one deep walk + CRUD part, then read-only sweeps of every screen size.
# The sweeps of different screen sizes never depend on each other, so the scheduler runs each
# as its own job (own database copy, own server, own browser). Names must match tests/human/journey.py VIEWPORTS.
HUMAN_VIEWPORTS = ["small-phone", "phone", "phone-landscape", "tablet", "laptop", "desktop", "wide"]
