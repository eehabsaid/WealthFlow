"""What a person can do: type, click, pick from a list, open menus."""

from tests.core.themes import theme_ids
from playwright.sync_api import Error as PlaywrightError

IDLE_MS = 8000
TYPE_DELAY_MS = 15


class Human:
    def __init__(self, page, base_url, mobile=False):
        self.page = page
        self.base_url = base_url
        self.mobile = mobile

    def settle(self, ms=350):
        try:
            self.page.wait_for_load_state("networkidle", timeout=IDLE_MS)
        except PlaywrightError:
            pass  # long polling pages never go fully idle
        self.page.wait_for_timeout(ms)

    def click(self, locator):
        locator.click()  # Playwright refuses hidden, disabled or covered targets
        self.settle()

    def reveal(self, locator):
        """A long table folds its extra rows; a person presses 'show all rows' to reach them."""
        if locator.is_visible():
            return
        toggle = self.page.locator("#main-content .wf-table-toggle-btn:visible").first
        if toggle.count():
            self.click(toggle)

    def expand_collapsed_tables(self):
        """Read the whole list the way a person does: unfold every folded table in the page.
        A long table folds its extra rows behind a 'show all rows' button; the journey presses
        it, and keeps pressing while the page still folds rows (late renders re-fold)."""
        for _ in range(20):
            pending = self.page.locator('#main-content .wf-table-toggle-btn:not([data-showing="true"]):visible')
            if pending.count():
                for i in range(pending.count()):
                    pending.nth(i).click()
                self.page.wait_for_timeout(250)
            else:
                self.page.wait_for_timeout(250)
                if self.page.locator("#main-content table tbody tr").count():
                    break
        self.settle()

    def type(self, selector, text):
        field = self.page.locator(selector)
        field.click()
        field.press("ControlOrMeta+a")
        field.press("Delete")
        field.press_sequentially(text, delay=TYPE_DELAY_MS)

    def pick_text(self, selector, option_text):
        field = self.page.locator(selector)
        option = field.locator("option", has_text=option_text).first
        field.select_option(value=option.get_attribute("value"))
        self.settle(150)

    def sign_in(self, username, password):
        self.page.goto(f"{self.base_url}/accounts/login/")  # typing the address bar
        self.type("#loginUsernameInput", username)
        self.type("#passwordInput", password)
        self.click(self.page.locator("button[type=submit]").first)
        self.page.locator("#sidebar .nav-item").first.wait_for(state="attached")
        self.settle(800)

    def open_menu(self):
        if self.mobile and not self.page.locator("#sidebar.open").count():
            self.click(self.page.locator("#mobile-nav-trigger:visible").first)

    def go(self, route):
        self.open_menu()
        self.click(self.page.locator(f'#sidebar .nav-item[data-route="{route}"]'))

    def routes(self):
        items = self.page.locator("#sidebar .nav-item")
        return [items.nth(i).get_attribute("data-route") for i in range(items.count())]

    def language(self, code):
        self.click(self.page.locator("#langBtn"))
        self.click(self.page.locator(f"#langMenu a[onclick*=\"loadLanguage('{code}')\"]"))
        self.settle(700)

    def theme(self, name):
        for _ in range(len(theme_ids())):
            if self.page.locator("html").get_attribute("data-theme") == name:
                return
            self.click(self.page.locator("#themeToggleBtn"))

    def close_dialog(self):
        close = self.page.locator(".modal.show .btn-close:visible").first
        if not close.count():
            close = self.page.locator(".modal.show [data-bs-dismiss=modal]:visible").first
        self.click(close)
        self.page.locator(".modal.show").first.wait_for(state="hidden")
