"""The documentation generator offers every registered theme, including both Lavender themes, in every language."""

import json
from pathlib import Path

from django.conf import settings
from django.test import SimpleTestCase

from core.services.themes import get_theme_registry

LAVENDER = ("lavender-mist", "lavender-mist-nightfall")
BASE = Path(settings.BASE_DIR)


class DocEngineThemeTests(SimpleTestCase):
    def test_all_themes_run_uses_the_registry(self):
        source = (BASE / "core/views/settings/documentation/documentation_run_views.py").read_text(encoding="utf-8")
        self.assertIn('themes = [theme["id"] for theme in get_theme_registry()]', source)

    def test_theme_dropdown_is_built_from_the_registry(self):
        source = (BASE / "static/js/settings/documentation/documentation_layout.js").read_text(encoding="utf-8")
        self.assertIn("window.WFTheme.themes", source)
        self.assertIn("theme_name_${theme.id}", source)

    def test_lavender_themes_are_registered_and_named_in_every_language(self):
        ids = [t["id"] for t in get_theme_registry()]
        for theme_id in LAVENDER:
            self.assertIn(theme_id, ids)
        for lang in ("en", "ar", "fr", "de"):
            names = json.loads((BASE / "static" / "i18n" / f"{lang}.json").read_text(encoding="utf-8"))
            for theme_id in LAVENDER:
                self.assertIn(f"theme_name_{theme_id}", names, f"{lang}: {theme_id}")
