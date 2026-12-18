"""One shared divider sits between the page title and the tabs on every tabbed page."""

from pathlib import Path

from django.conf import settings
from django.test import SimpleTestCase


class TabDividerStyleTests(SimpleTestCase):
    def _read(self, *parts):
        return (Path(settings.BASE_DIR) / "static" / "css" / Path(*parts)).read_text(encoding="utf-8")

    def test_divider_is_shared_and_imported(self):
        self.assertIn(".wf-tabs-shell::before", self._read("components", "tab_divider.css"))
        self.assertIn("components/tab_divider.css", self._read("main", "index.css"))

    def test_every_theme_sets_its_own_divider_colour(self):
        themes = sorted(path for path in (Path(settings.BASE_DIR) / "static" / "css" / "themes").iterdir() if path.is_dir())
        self.assertGreaterEqual(len(themes), 2)
        for theme in themes:
            text = "".join(part.read_text(encoding="utf-8") for part in theme.glob("*.css"))
            self.assertIn("--tab-divider-rgb:", text, theme.name)
        self.assertNotIn("data-theme", self._read("components", "tab_divider.css"))

    def test_year_row_gets_no_line(self):
        css = self._read("components", "tab_divider.css")
        self.assertNotIn("div:has(> .employment-section-label)", css)
        self.assertIn("div:has(> .employment-section-label + .wf-tabs-shell)::before", css)

    def test_cards_do_not_draw_a_second_line(self):
        self.assertNotIn(".portfolio-card::before", self._read("cards", "kpi_panels.css"))

    def test_narrow_screen_rules_are_imported(self):
        self.assertIn("narrow_screens.css", self._read("financial_advisor", "index.css"))
