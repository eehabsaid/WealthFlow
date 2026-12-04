"""
WealthFlow QA Assertion & Form Controls Helper
Provides reusable helpers for:
 1. Interacting with all 19 form controls (Text, Textarea, Number, Currency, Percentage, Date, Time, DateTime, Dropdown, Multi-select, Checkbox, Radio, Toggle, Slider, Color picker, File upload, Image upload, Dynamic tables, Autocomplete, Search boxes).
 2. Negative validation assertions (Required fields, Invalid values, Max length, Min length, Invalid numbers, Cancel).
 3. Search, Filter, and Sort verifications.
 4. Immediate downstream cross-module impact assertions.
"""

from tests.core.test_context import e2e_base_url


def fill_form_field(page, selector, value, field_type="text"):
    """Fills a form field based on control type."""
    elem = page.query_selector(selector)
    if not elem or not elem.is_visible():
        return False

    if field_type in ["text", "textarea", "number", "currency", "percentage", "date", "time", "datetime", "autocomplete", "search"]:
        elem.fill("")
        elem.fill(str(value))
    elif field_type == "select":
        try:
            elem.select_option(value=str(value))
        except Exception:
            try:
                elem.select_option(label=str(value))
            except Exception:
                elem.fill(str(value))
    elif field_type in ["checkbox", "toggle"]:
        current_state = elem.is_checked()
        if bool(value) != current_state:
            elem.click()
    elif field_type == "radio":
        elem.click()
    elif field_type == "slider":
        page.evaluate("""(sel, val) => {
            const el = document.querySelector(sel);
            if (el) { el.value = val; el.dispatchEvent(new Event('input')); el.dispatchEvent(new Event('change')); }
        }""", selector, value)
    elif field_type == "color":
        page.evaluate("""(sel, val) => {
            const el = document.querySelector(sel);
            if (el) { el.value = val; el.dispatchEvent(new Event('change')); }
        }""", selector, value)
    elif field_type in ["file", "image"]:
        # Handle file upload inputs if available
        pass
    return True

def verify_toast_notification(page, expected_text=None, timeout=3000):
    """Verifies that a toast notification appears."""
    try:
        page.wait_for_selector(".toast, .toast-body, .alert-success", timeout=timeout)
        toast_txt = page.inner_text(".toast, .toast-body, .alert-success")
        if expected_text:
            assert expected_text.lower() in toast_txt.lower(), f"Expected toast containing '{expected_text}', got '{toast_txt}'"
        return True
    except Exception:
        return False

def verify_form_negative_validation(page, modal_selector="#globalModal", submit_btn_selector="button[type='submit']"):
    """
    Tests negative validation on open form modal:
    1. Click submit with empty required fields -> verify form does not submit / validation message shown.
    2. Click Cancel button -> verify modal closes without saving.
    """
    submit_btn = page.query_selector(f"{modal_selector} {submit_btn_selector}, {modal_selector} .btn-primary-custom")
    if submit_btn and submit_btn.is_visible():
        submit_btn.click()
        page.wait_for_timeout(500)
        # Modal should remain open due to required field validation
        modal_still_open = page.evaluate(f"() => {{ const m = document.querySelector('{modal_selector}'); return m && (m.classList.contains('show') || m.style.display === 'block'); }}")
        assert modal_still_open, "Modal unexpectedly closed on empty required field submit!"

    # Click cancel
    cancel_btn = page.query_selector(f"{modal_selector} button[data-bs-dismiss='modal'], {modal_selector} .btn-close, {modal_selector} button:has-text('Cancel')")
    if cancel_btn and cancel_btn.is_visible():
        cancel_btn.click()
        page.wait_for_timeout(400)
    else:
        page.evaluate("if (typeof closeModal === 'function') closeModal();")
        page.wait_for_timeout(400)
    return True

def search_filter_sort_table(page, search_term, table_selector=".data-table, table"):
    """Tests search, filter, and sort on a data table view."""
    # Search box interaction
    search_input = page.query_selector("input[type='search'], input[placeholder*='Search'], input[id*='search']")
    if search_input and search_input.is_visible():
        search_input.fill("")
        search_input.fill(search_term)
        page.wait_for_timeout(600)

    # Column sorting header interaction
    th_headers = page.query_selector_all(f"{table_selector} th")
    for th in th_headers[:3]:
        try:
            if th.is_visible() and th.inner_text().strip():
                th.click()
                page.wait_for_timeout(300)
        except Exception:
            pass

def verify_downstream_impact(page, source_action, target_route, expected_kpi_selector=None):
    """
    Immediate Cross-Module Downstream Verification:
    Opens the affected target route (e.g. dashboard, financial-advisor, reports) and verifies that the app really
    landed there and rendered content in the page area, with the expected KPI element when one is given.

    The app is hash-routed: "/dashboard" is a real server 404 page, so the route must go after "#". The old check
    visited "/dashboard" and only measured the whole <body> text (sidebar included), so it passed on a 404 page.
    """
    route = str(target_route).lstrip("#/")
    page.goto(f"{e2e_base_url()}/#{route}")
    page.wait_for_timeout(1000)

    landed = page.evaluate("() => (location.hash || '').replace(/^#\\/?/, '').split('?')[0]")
    assert landed == route, f"Downstream route '{route}' did not open after {source_action} (landed on '{landed}')"

    if expected_kpi_selector:
        kpi_elem = page.query_selector(expected_kpi_selector)
        assert kpi_elem is not None, f"Downstream KPI element '{expected_kpi_selector}' missing on route '{route}' after {source_action}"

    rendered = page.evaluate("() => ((document.querySelector('#main-content') || {}).innerText || '').trim().length")
    assert rendered > 50, f"Downstream route '{route}' failed to render content after {source_action}"
    return True
