"""Shared fixtures and page helpers for the permission matrix module.

Probe users are created in the disposable E2E DB via django_exec and removed
again when the module finishes, so serial runs leave no trace.
"""

from tests.core.test_context import TestContext, e2e_base_url
from tests.modules.e2e_settings import django_exec

BASE = e2e_base_url()
PASSWORD = "Eehabdev1"

PROBE_USERS = ("pm_matrix_cat", "pm_matrix_settings", "pm_matrix_none")

FIXTURE = """
from django.contrib.auth import get_user_model
from core.models import PagePermission, UserProfile

User = get_user_model()
pages = {
    "pm_matrix_cat": ["expense-categories"],
    "pm_matrix_settings": ["settings"],
    "pm_matrix_none": [],
}
for name, keys in pages.items():
    user = User.objects.filter(username=name).first()
    if user is None:
        user = User.objects.create_user(
            username=name, email=name + "@example.test", password="Eehabdev1"
        )
    UserProfile.objects.filter(user=user).update(onboarding_completed=True)
    PagePermission.objects.filter(user=user).delete()
    for key in keys:
        PagePermission.objects.create(user=user, page=key, granted=True)
print("PROBE_USERS:OK")
"""

CLEANUP = f"""
from django.contrib.auth import get_user_model
User = get_user_model()
User.objects.filter(username__in={list(PROBE_USERS)!r}).delete()
print("PROBE_CLEANUP:OK")
"""

TAB_IDS = (
    "Array.from(document.querySelectorAll('#settingsTabsBar .wf-tab'))"
    ".map((b) => b.getAttribute('data-i18n') || '')"
)


def ensure_probe_users():
    django_exec(FIXTURE)


def cleanup_probe_users():
    django_exec(CLEANUP)


def probe_page(context, username):
    """A fresh browser logged in as one probe user; the main session is untouched."""
    ctx = TestContext(
        context.playwright,
        headed=context.headed,
        slow_mo=context.slow_mo,
        device="desktop",
        theme=context.theme,
    )
    assert ctx.login(username=username, password=PASSWORD), f"login failed: {username}"
    ctx.page.wait_for_timeout(
        1200
    )  # SPA boot: /api/auth/me/ -> routing -> first render
    return ctx


def tab_ids(page):
    return page.evaluate(TAB_IDS)


def current_hash(page):
    return page.evaluate("location.hash.replace('#', '')")


def api_categories(page):
    body = page.evaluate(
        "async (u) => { const r = await fetch(u); return await r.json(); }",
        "/api/expense-categories/",
    )
    return (body or {}).get("categories", [])


def step(reporter, shots, page, name, ok, detail):
    shot = shots.capture(
        page,
        "permission_matrix",
        name.split(" ")[0],
        "none",
        "view",
        "ok" if ok else "fail",
    )
    reporter.add_step(
        name,
        "Settings > Categories",
        "PASS" if ok else "FAIL",
        detail,
        screenshot_path=shot,
    )
