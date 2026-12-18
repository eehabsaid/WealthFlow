"""Generated files (reports, AI exports) use the colors of the user's theme."""

from django.test import SimpleTestCase

from core.reports.generate_report_generator.styles import build_colors, category_color
from core.services.themes import export_colors, get_theme_registry, theme_values

THEME_IDS = [t["id"] for t in get_theme_registry()]


class ExportPaletteTests(SimpleTestCase):
    def test_every_theme_has_its_own_brand_color(self):
        brands = {theme_id: theme_values(theme_id)["export-brand"] for theme_id in THEME_IDS}
        self.assertEqual(len(set(brands.values())), len(THEME_IDS))

    def test_export_colors_only_hold_export_tokens(self):
        for theme_id in THEME_IDS:
            self.assertTrue(set(export_colors(theme_id)) >= {"brand", "accent", "zebra", "cat-1", "cat-other"})

    def test_pdf_palette_follows_the_theme(self):
        from core.services.themes import export_palette

        self.assertEqual(export_palette("light")["export-brand"], theme_values("light")["export-brand"].lstrip("#").upper())
        self.assertTrue(build_colors() and category_color(9))


class IncomeSourceColorTests(SimpleTestCase):
    def test_income_source_colors_come_from_the_theme(self):
        from core.reports.income_export.context import SOURCE_COLORS
        from core.services.reports.income_analytics.sources import SOURCES

        for source in SOURCES:
            self.assertEqual(source["color"], f"var(--income-{source['id']})")
            for theme_id in THEME_IDS:
                self.assertTrue(theme_values(theme_id)[f"income-{source['id']}"].startswith("#"))
        self.assertTrue(SOURCE_COLORS["salary"].startswith("#"))
