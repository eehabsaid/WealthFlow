"""WealthFlow QA Module — Settings > Categories permission matrix (UI half).

The Expense Categories page moved into Settings > Categories; the access key
stays "expense-categories". The server half of the matrix (the data API
enforces login only, like /api/budgets/) is pinned by
core/tests/auth/test_categories_permission_matrix.py.

Each scenario logs in through its own browser; the suite's main session (the
sysadmin) is used only by scenario D. Probe users are created in the
disposable DB and removed again when the module finishes.

  A. expense-categories only: lands on #settings-categories, exactly one tab
     (Categories), full CRUD through the tab's own UI.
  B. settings only: #settings-categories redirects to #settings-languages and
     no Categories tab is rendered.
  C. no permissions: lands on the welcome page; the settings hash is forced
     back to welcome.
  D. sysadmin: every tab, first three in order Languages, Categories,
     Companies.

Split into flat siblings inside the package (200-line rule):
  - common.py    — probe-user fixtures, login helper, shared page evaluators
  - scenarios.py — scenarios A–D
"""

from tests.modules.permission_matrix.common import (
    cleanup_probe_users,
    ensure_probe_users,
)
from tests.modules.permission_matrix.scenarios import (
    scenario_a_cat_only,
    scenario_b_settings_only,
    scenario_c_no_permissions,
    scenario_d_sysadmin,
)

SCENARIOS = (
    scenario_d_sysadmin,  # the main session is still the sysadmin here
    scenario_a_cat_only,
    scenario_b_settings_only,
    scenario_c_no_permissions,
)


def test_permission_matrix_module(context, reporter, screenshot_logger):
    reporter.pages_visited.add("Settings > Categories permission matrix")
    ensure_probe_users()
    try:
        for scenario in SCENARIOS:
            try:
                scenario(context, reporter, screenshot_logger)
            except Exception as ex:
                # A broken scenario must fail its own steps, not hide the rest.
                screenshot_logger.capture(
                    context.page, "permission_matrix", "error", "none", "fail", "fail"
                )
                reporter.add_step(
                    f"Permission matrix {scenario.__name__}",
                    "Settings > Categories",
                    "FAIL",
                    f"Exception: {ex}",
                )
    finally:
        cleanup_probe_users()
