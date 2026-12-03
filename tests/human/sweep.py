"""Visit every sidebar page, open every tab and every add/edit window, like a curious user."""

import re

from playwright.sync_api import Error as PlaywrightError

from tests.human.checks import active_menu_routes, direction, screen_problems, untranslated

MAX_TABS = 40
MAX_WINDOWS = 8
# Openers only: these show a window. Save/delete buttons are exercised by the CRUD flows.
OPENER = re.compile(r"^show\w*Modal\(|^show\w*Details\(|^show\w*History\(")


def check(session, label, extra=()):
    session.human.settle()
    page = session.human.page
    problems = list(extra) + screen_problems(page)
    if session.lang != "en":
        problems += untranslated(page, session.lang)
    if direction(page) != ("rtl" if session.lang == "ar" else "ltr"):
        problems.append(f"wrong text direction for {session.lang}")
    problems += session.monitor.drain()
    session.record(label, problems)


def _tab_count(page):
    return page.locator("#main-content .wf-tab:not(.wf-more-toggle)").count()


def sweep_tabs(session, route, label):
    page = session.human.page
    for index in range(min(_tab_count(page), MAX_TABS)):
        tab = page.locator("#main-content .wf-tab:not(.wf-more-toggle)").nth(index)
        try:
            if not tab.is_visible():
                session.human.click(page.locator("#main-content .wf-more-toggle:visible").first)
                tab = page.locator("#main-content .wf-tab:not(.wf-more-toggle)").nth(index)
            name = tab.inner_text().strip() or f"#{index}"
            session.human.click(tab)
        except PlaywrightError as exc:
            session.record(f"{label} tab #{index}", [f"cannot be clicked: {str(exc).splitlines()[0]}"])
            continue
        check(session, f"{label} > {name}")
        sweep_windows(session, f"{label} > {name}")


def sweep_windows(session, label):
    page = session.human.page
    seen = set()
    buttons = page.locator("#main-content button[onclick]:visible")
    for index in range(buttons.count()):
        if len(seen) >= MAX_WINDOWS or index >= buttons.count():
            break
        button = buttons.nth(index)
        handler = button.get_attribute("onclick") or ""
        match = OPENER.match(handler)
        key = match and (match.group(0), "null" in handler or "()" in handler)
        if not match or key in seen or (route_key := (label.split(" > ")[0], key)) in session.windows:
            continue
        seen.add(key)
        session.windows.add(route_key)
        try:
            session.human.click(button)
            page.locator(".modal.show").first.wait_for(timeout=6000)
            check(session, f"{label} window {match.group(0)[:-1]}")
            session.human.close_dialog()
        except PlaywrightError as exc:
            session.record(f"{label} window {match.group(0)[:-1]}", [str(exc).splitlines()[0]] + session.monitor.drain())
            session.recover()


def sweep_pages(session, label, deep=True):
    for route in session.human.routes():
        name = f"{label} {route}"
        try:
            session.human.go(route)
        except PlaywrightError as exc:
            session.record(name, [f"menu item cannot be clicked: {str(exc).splitlines()[0]}"])
            session.recover()
            continue
        active = active_menu_routes(session.human.page)
        wrong = [] if active == [route] else [f"menu highlights {active or 'nothing'} instead of {route}"]
        check(session, name, wrong)
        if deep:
            sweep_windows(session, name)
            sweep_tabs(session, route, name)
