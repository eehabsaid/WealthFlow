"""One signed-in browser window: its person, its watchdog and its findings."""

from tests.core.cdn_fallback import install_cdn_fallback
from tests.human.actor import Human
from tests.human.monitor import Monitor


class Session:
    def __init__(self, browser, base_url, credentials, reporter, shots, viewport, mobile=False):
        self.context = browser.new_context(
            viewport={"width": viewport[0], "height": viewport[1]}, is_mobile=mobile, has_touch=mobile, accept_downloads=True
        )
        self.context.set_default_timeout(10000)
        page = self.context.new_page()
        install_cdn_fallback(page)
        self.reporter, self.shots, self.lang, self.windows = reporter, shots, "en", set()
        self.monitor = Monitor(page, base_url)
        self.human = Human(page, base_url, mobile)
        self.human.sign_in(*credentials)

    def record(self, label, problems):
        if not problems:
            self.reporter.add_step(label, "Human journey", "PASS", "looks and behaves correctly")
            return
        shot = self.shots.capture(self.human.page, "human", label, status="fail")
        self.reporter.add_step(label, "Human journey", "FAIL", " | ".join(problems), screenshot_path=shot)
        print(f"  [FAIL] {label}: {' | '.join(problems)}", flush=True)

    def recover(self):
        """Do what a stuck person does: reload the page."""
        self.human.page.reload()
        self.human.settle(800)
        self.monitor.drain()

    def close(self):
        self.context.close()
