"""IncomeModesMixin: Advanced Reports > Income shows one compare mode at a time, so the documentation photographs
Year vs Year, Month vs Month, and Multi-Year on their own as nested views of the Income tab (Off is the tab's own screenshot).
See this package's __init__.py for the sibling list and composition conventions."""
from playwright.sync_api import Page

from ai.doc_engine.playwright_engine.capture_runner.helpers import (
    check_cancelled_and_exit, log)
from ai.doc_engine.services.navigation_planner import sanitize_filename

INCOME_TAB_ID = "income"
INCOME_MODES = ("yoy", "mom", "multi")


class IncomeModesMixin:
    def capture_income_modes(self, page: Page, prefix: str) -> None:
        """One screenshot per compare mode, then back to Off."""
        for mode in INCOME_MODES:
            check_cancelled_and_exit(self.manifest_service)
            button = page.locator(f'#incomeModeSeg button[data-v="{mode}"]')
            if not button.count():
                log(f"     Income mode '{mode}' not found. Skipping it.")
                continue
            title = button.first.inner_text().strip()
            button.first.click()
            page.wait_for_selector(f'#incomeModeSeg button[data-v="{mode}"].on', timeout=15000)
            self.wait_for_charts(page)
            log(f"        -> Capturing Income mode: {title}")
            self.global_context["nested_tab_id"] = f"income_{mode}"
            self.global_context["page_title"] = title or None
            self.capture_screenshot(page, f"{prefix}_{sanitize_filename(mode)}")
            self.global_context["nested_tab_id"] = None
        page.locator('#incomeModeSeg button[data-v="off"]').first.click()
        page.wait_for_selector('#incomeModeSeg button[data-v="off"].on', timeout=15000)
