"""Settings > Categories permission matrix — the server-side half.

The Expense Categories page moved into Settings (route settings-categories;
access key "expense-categories" unchanged). The UI half of the matrix (which
tabs a user sees, redirects) is covered by the permission_matrix E2E module
(tests/modules/permission_matrix.py); this file pins the server contract:

- /api/expense-categories/ enforces authentication ONLY: 401 anonymous, full
  CRUD for any logged-in user whatever page permissions they hold — the same
  convention as /api/budgets/ and every other main-app data API. Page
  permissions gate the UI (tab visibility + client routing), not the API.
- /api/auth/me/ exposes the effective keys that drive that UI gating.
"""

import json

from django.contrib.auth import get_user_model
from django.test import TestCase

from core.authentication.services import AuthWorkflowService
from core.authentication.utils.auth_utils import effective_permission_keys
from core.models.permissions import PagePermission

User = get_user_model()
PASSWORD = "pw12345"


def _make_user(username, pages=(), sysadmin=False):
    user = User.objects.create_user(username=username, password=PASSWORD)
    if sysadmin:
        profile = AuthWorkflowService.get_profile(user)
        profile.is_sysadmin = True
        profile.save(update_fields=["is_sysadmin"])
    for page in pages:
        PagePermission.objects.create(user=user, page=page, granted=True)
    return user


class CategoriesPermissionMatrixTests(TestCase):
    def setUp(self):
        self.cat_only = _make_user("cat_only", pages=["expense-categories"])
        self.settings_only = _make_user("settings_only", pages=["settings"])
        self.expenses_only = _make_user("expenses_only", pages=["expenses"])
        self.nobody = _make_user("nobody")
        self.boss = _make_user("boss", sysadmin=True)

    def test_anonymous_is_rejected_by_both_apis(self):
        self.client.logout()
        self.assertEqual(self.client.get("/api/expense-categories/").status_code, 401)
        self.assertEqual(self.client.get("/api/budgets/").status_code, 401)

    def test_expense_categories_api_is_auth_only_for_every_permission_shape(self):
        """The API never enforced page permissions and must not start to:
        expenses-only, settings-only, no-permissions and expense-categories-only
        users all get the same full CRUD (200/201/200/200)."""
        for user in (
            self.cat_only,
            self.settings_only,
            self.expenses_only,
            self.nobody,
            self.boss,
        ):
            with self.subTest(user=user.username):
                self.client.force_login(user)
                self.assertEqual(
                    self.client.get("/api/expense-categories/").status_code, 200
                )
                res = self.client.post(
                    "/api/expense-categories/",
                    data=json.dumps({"name": f"cat-{user.username}"}),
                    content_type="application/json",
                )
                self.assertEqual(res.status_code, 201)
                cat_id = res.json()["id"]
                res = self.client.put(
                    f"/api/expense-categories/{cat_id}/",
                    data=json.dumps({"name": f"cat-{user.username}-edited"}),
                    content_type="application/json",
                )
                self.assertEqual(res.status_code, 200)
                self.assertEqual(
                    self.client.delete(
                        f"/api/expense-categories/{cat_id}/"
                    ).status_code,
                    200,
                )

    def test_budgets_api_shows_the_same_convention(self):
        """Comparison API from the audit: /api/budgets/ is auth-only too."""
        for user in (self.expenses_only, self.nobody):
            with self.subTest(user=user.username):
                self.client.force_login(user)
                self.assertEqual(self.client.get("/api/budgets/").status_code, 200)

    def test_allowed_pages_drive_the_ui_gating(self):
        """What /api/auth/me/ reports, and therefore what the client shows:
        expense-categories-only -> just that key; settings-only -> just
        "settings"; nobody -> []; sysadmin -> every grantable key."""
        cases = [
            (self.cat_only, {"expense-categories"}),
            (self.settings_only, {"settings"}),
            (self.nobody, set()),
        ]
        for user, expected in cases:
            with self.subTest(user=user.username):
                self.client.force_login(user)
                self.assertEqual(
                    set(self.client.get("/api/auth/me/").json()["allowed_pages"]),
                    expected,
                )

        self.client.force_login(self.boss)
        keys = effective_permission_keys(self.boss)
        self.assertIn("expense-categories", keys)
        self.assertIn("settings", keys)
        self.assertNotIn("settings_users", keys)  # sysadmin-locked tabs stay out
        me = self.client.get("/api/auth/me/").json()
        self.assertEqual(set(me["allowed_pages"]), set(keys))

    def test_expense_categories_key_stays_the_access_key_for_the_settings_tab(self):
        """The tab moved into Settings but kept its permission key — the E2E
        module and the frontend routing both rely on this contract."""
        self.client.force_login(self.cat_only)
        me = self.client.get("/api/auth/me/").json()
        self.assertIn("expense-categories", me["allowed_pages"])
        from core.constants.roles import SETTINGS_TAB_KEYS

        self.assertNotIn("expense-categories", SETTINGS_TAB_KEYS)
