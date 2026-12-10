"""
WealthFlow QA Module — Advanced Reports → Income tab
Tests:
 1. Open Advanced Reports → Income; filter bar and content render.
 2. Switch all 3 compare modes (Off / Year vs Year / Month vs Month).
 3. Toggle a month chip and a source chip (and back).
 4. Open the drill-down drawer from a table row, close it with Escape.
 5. Switch to Arabic (dir=rtl), then back to English.
 6. Download the Excel and PDF exports and verify the files.
"""

from tests.core.download_verifier import verify_downloaded_file, download_path


def test_reports_income(context, reporter, screenshot_logger):
    context.page.wait_for_selector("#main-content", timeout=20000)
    # Navigate the router to Advanced Reports (like the sidebar) so a later
    # language switch re-renders this route, then open the Income sub-tab.
    context.page.evaluate("navigate('advanced-reports')")
    context.page.wait_for_timeout(800)
    context.page.evaluate("renderAdvancedReports('income')")
    context.page.wait_for_selector("#incomeModeSeg", timeout=20000)
    more_toggle = context.page.locator("#advancedReportsTabsBar .wf-more-toggle")
    more_toggle.click()
    # The menu fades in over 0.3s; a person reads it once it is visible, so the test waits for that too.
    context.page.wait_for_function(
        """() => {
            const item = document.querySelector('#advancedReportsTabsBar .wf-more-menu [data-i18n="income_tab"]');
            const button = item && item.closest("button");
            return Boolean(button) && getComputedStyle(button).visibility !== "hidden";
        }""",
        timeout=5000,
    )
    tab_layout = context.page.evaluate(
        """() => {
            const bar = document.getElementById("advancedReportsTabsBar");
            const incomeTab = bar.querySelector('.wf-more-menu [data-i18n="income_tab"]');
            const style = incomeTab ? window.getComputedStyle(incomeTab.closest("button")) : null;
            return {
                visibleMainTabs: bar.querySelectorAll(".wf-main-tabs > button").length,
                moreToggle: Boolean(bar.querySelector(".wf-more-toggle")),
                overflowTabs: bar.querySelectorAll(".wf-more-menu button").length,
                incomeVisibleInMenu: Boolean(style && style.visibility !== "hidden" && style.display !== "none"),
            };
        }"""
    )
    more_toggle.click()
    reporter.add_step(
        "Advanced Reports tabs and More menu",
        "Advanced Reports",
        "PASS"
        if tab_layout
        == {
            "visibleMainTabs": 4,
            "moreToggle": True,
            "overflowTabs": 1,
            "incomeVisibleInMenu": True,
        }
        else "FAIL",
        f"Tab layout: {tab_layout}",
    )
    reporter.tabs_visited.add("Reports -> income")
    errors_before = len(context.console_errors)

    # All 3 compare modes: each must render KPI cards and a grand-total row (or the empty state)
    for mode in ("yoy", "mom", "off"):
        context.page.click(f"#incomeModeSeg button[data-v='{mode}']")
        context.page.wait_for_timeout(1200)
        rendered = context.page.evaluate(
            "() => !!document.querySelector('#incomeContent .income-kpi-hero, #incomeContent .income-empty')"
        )
        shot = screenshot_logger.capture(context.page, "reports", "income", mode, "view", "ok")
        reporter.add_step(f"Income mode switch: {mode}", "Advanced Reports", "PASS" if rendered else "FAIL",
                          "Mode switched, content rendered." if rendered else "No KPI cards / empty state rendered.",
                          screenshot_path=shot)

    # Salary basis toggle (Gross falls back to Net when no gross is recorded) and back
    context.page.click("#incomeBasisSeg button[data-v='gross']")
    context.page.wait_for_timeout(1000)
    context.page.click("#incomeBasisSeg button[data-v='net']")
    context.page.wait_for_timeout(1000)
    reporter.add_step("Income salary basis toggle", "Advanced Reports", "PASS", "Gross/Net toggled and reverted.")

    # Month chip toggle (off mode)
    context.page.click("#incomeMonthChips .income-month-chip[data-m='1']")
    context.page.wait_for_timeout(900)
    context.page.click("#incomeMonthChips .income-month-chip[data-m='1']")
    context.page.wait_for_timeout(900)
    reporter.add_step("Income month chip toggle", "Advanced Reports", "PASS", "Month chip toggled and reverted.")

    # Source chip toggle
    context.page.click("#incomeSrcChips .income-chip[data-s='bonus']")
    context.page.wait_for_timeout(900)
    context.page.click("#incomeSrcChips .income-chip[data-s='bonus']")
    context.page.wait_for_timeout(900)
    reporter.add_step("Income source chip toggle", "Advanced Reports", "PASS", "Source chip toggled and reverted.")

    # Drawer: open from a row, close with Escape
    context.page.click(".income-item >> nth=0")
    context.page.wait_for_timeout(500)
    open_state = context.page.evaluate("() => document.getElementById('incomeDrawer').classList.contains('open')")
    context.page.keyboard.press("Escape")
    context.page.wait_for_timeout(400)
    closed_state = context.page.evaluate("() => !document.getElementById('incomeDrawer').classList.contains('open')")
    if open_state and closed_state:
        reporter.add_step("Income drawer open/close", "Advanced Reports", "PASS", "Drawer opened from a row and closed with Escape.")
    else:
        reporter.add_step("Income drawer open/close", "Advanced Reports", "FAIL", f"open={open_state} closed={closed_state}")

    # Arabic: dir=rtl
    context.set_language("ar")
    context.page.wait_for_timeout(900)
    body_dir = context.page.evaluate("() => document.documentElement.getAttribute('dir') || 'ltr'")
    shot = screenshot_logger.capture(context.page, "reports", "income", "ar", "view", "ok")
    reporter.add_step("Income Arabic (dir=rtl)", "Advanced Reports", "PASS" if body_dir == "rtl" else "FAIL",
                      f"dir={body_dir}", screenshot_path=shot)
    context.set_language("en")
    context.page.wait_for_timeout(900)

    # Excel export
    try:
        with context.page.expect_download(timeout=4000) as dl_info:
            context.page.click("#incomeBtnXlsx")
        download = dl_info.value
        save_path = download_path(download.suggested_filename)
        download.save_as(save_path)
        verify_downloaded_file(save_path, expected_extension=".xlsx")
        reporter.add_step("Income Excel export", "Advanced Reports", "PASS", f"Verified xlsx file: {save_path}")
    except Exception as ex:
        reporter.add_step("Income Excel export", "Advanced Reports", "FAIL", f"Exception: {ex}")

    # PDF export
    try:
        with context.page.expect_download(timeout=4000) as dl_info:
            context.page.click("#incomeBtnPdf")
        download = dl_info.value
        save_path = download_path(download.suggested_filename)
        download.save_as(save_path)
        verify_downloaded_file(save_path, expected_extension=".pdf")
        reporter.add_step("Income PDF export", "Advanced Reports", "PASS", f"Verified pdf file: {save_path}")
    except Exception as ex:
        reporter.add_step("Income PDF export", "Advanced Reports", "FAIL", f"Exception: {ex}")

    new_errors = context.console_errors[errors_before:]
    if new_errors:
        reporter.add_step("Income console errors", "Advanced Reports", "FAIL", "; ".join(new_errors[:5]))
    else:
        reporter.add_step("Income console errors", "Advanced Reports", "PASS", "Zero new console errors.")
