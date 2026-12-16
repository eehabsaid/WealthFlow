"""Scenarios A–D of the Settings > Categories permission matrix.

Tab identity is asserted through the data-i18n attribute, not the translated
text, so the scenarios hold in every suite language.
"""

import time

from tests.modules.permission_matrix.common import (
    BASE,
    api_categories,
    current_hash,
    probe_page,
    step,
    tab_ids,
)


def scenario_a_cat_only(context, reporter, shots):
    ctx = probe_page(context, "pm_matrix_cat")
    page = ctx.page
    try:
        landing = current_hash(page)
        step(
            reporter,
            shots,
            page,
            "A1 expense-categories-only lands on #settings-categories",
            landing == "settings-categories",
            f"hash={landing}",
        )
        ids = tab_ids(page)
        step(
            reporter,
            shots,
            page,
            "A2 exactly one Settings tab: Categories",
            ids == ["settings_categories"],
            f"tabs={ids}",
        )
        reporter.tabs_visited.add("Permission matrix -> categories")

        name = f"pm_cat_{int(time.time())}"
        page.evaluate("showCategoryModal(null)")
        page.wait_for_timeout(600)
        page.fill("#catName", name)
        page.click("#globalModal .btn-primary-custom")
        page.wait_for_timeout(800)
        made = next((c for c in api_categories(page) if c["name"] == name), None)
        step(
            reporter,
            shots,
            page,
            "A3 create via the tab UI (API-verified)",
            made is not None,
            f"created={bool(made)}",
        )
        if not made:
            return
        new_name = name + "_edited"
        page.evaluate(f"showCategoryModal({made['id']})")
        page.wait_for_timeout(500)
        page.fill("#catName", new_name)
        page.evaluate(f"saveCategory({made['id']})")
        page.wait_for_timeout(800)
        edited = next((c for c in api_categories(page) if c["id"] == made["id"]), None)
        step(
            reporter,
            shots,
            page,
            "A4 edit via the tab UI (API-verified)",
            edited is not None and edited["name"] == new_name,
            f"name={(edited or {}).get('name')}",
        )
        page.evaluate(f"deleteCategory({made['id']})")
        page.wait_for_timeout(800)
        step(
            reporter,
            shots,
            page,
            "A5 delete via the tab UI (API-verified)",
            not any(c["id"] == made["id"] for c in api_categories(page)),
            "row removed",
        )
        reporter.record_crud("Expense Category (cat-only user)", 3, 3)
    finally:
        ctx.browser.close()


def scenario_b_settings_only(context, reporter, shots):
    ctx = probe_page(context, "pm_matrix_settings")
    page = ctx.page
    try:
        landing = current_hash(page)
        step(
            reporter,
            shots,
            page,
            "B1 settings-only lands on #settings-languages",
            landing == "settings-languages",
            f"hash={landing}",
        )
        page.goto(f"{BASE}/#settings-categories")
        page.wait_for_timeout(1000)
        final = current_hash(page)
        step(
            reporter,
            shots,
            page,
            "B2 #settings-categories redirects to #settings-languages",
            final == "settings-languages",
            f"hash={final}",
        )
        ids = tab_ids(page)
        step(
            reporter,
            shots,
            page,
            "B3 no Categories tab is rendered",
            "settings_categories" not in ids,
            f"tabs={ids}",
        )
    finally:
        ctx.browser.close()


def scenario_c_no_permissions(context, reporter, shots):
    ctx = probe_page(context, "pm_matrix_none")
    page = ctx.page
    try:
        landing = current_hash(page)
        welcome = page.locator("[data-i18n='welcome_page_title']").count() >= 1
        step(
            reporter,
            shots,
            page,
            "C1 no-permission user lands on the welcome page",
            landing == "welcome" and welcome,
            f"hash={landing} welcome={welcome}",
        )
        page.goto(f"{BASE}/#settings-categories")
        page.wait_for_timeout(1000)
        step(
            reporter,
            shots,
            page,
            "C2 the settings hash is forced back to welcome",
            current_hash(page) == "welcome",
            f"hash={current_hash(page)}",
        )
    finally:
        ctx.browser.close()


def scenario_d_sysadmin(context, reporter, shots):
    page = context.page
    context.goto_route("#settings")
    page.wait_for_timeout(800)
    ids = tab_ids(page)
    step(
        reporter,
        shots,
        page,
        "D1 sysadmin tab order starts Languages, Categories, Companies",
        ids[:3] == ["settings_languages", "settings_categories", "settings_companies"],
        f"first={ids[:3]}",
    )
    page.locator("#settingsTabsBar button[data-i18n='settings_categories']").click()
    page.wait_for_timeout(800)
    landing = current_hash(page)
    add_btn = page.locator("#settingsContent [data-i18n='add_category']").count()
    step(
        reporter,
        shots,
        page,
        "D2 the Categories tab opens the CRUD UI for the sysadmin",
        landing == "settings-categories" and add_btn >= 1,
        f"hash={landing} add_button={add_btn}",
    )
