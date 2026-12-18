"""Themes are discovered from static/css/themes/<id>/: one folder per theme, nothing else names one."""

import json
import re
import tempfile
from pathlib import Path

from django.conf import settings
from django.test import Client, SimpleTestCase, TestCase, override_settings

from core.services.themes import get_theme_registry, theme_mode

BASE = Path(settings.BASE_DIR)
THEMES_DIR = BASE / "static" / "css" / "themes"
LANGUAGES = ("en", "ar", "fr", "de")
COLOR_LITERAL = re.compile(
    r"(?<![\w&/])#(?:[0-9a-fA-F]{8}|[0-9a-fA-F]{6}|[0-9a-fA-F]{3,4})(?![\w-])"
    r"|\b(?:rgba?|hsla?)\(\s*\d[^)]*\)"
)
THEME_SELECTOR = re.compile(r"\[data-(?:bs-)?theme\s*[~|^$*]?=")
# Colours stored as data (what a user picked, or the default offered for that choice) or generated per series.
ALLOWED_LITERALS = {
    "static/js/expenses/categories.js": {"#0d6efd"},
    "static/js/settings/companies/modal.js": {"#0d6efd"},
    "static/js/settings/cert_status_settings.js": {"#1a6ef5"},
    "static/js/reports/index/data.js": {"#1a6ef5"},
}
ALLOWED_GENERATED = {"static/js/advanced_reports/income/multi.js"}
SCANNED = (
    ("static", "*.css"),
    ("static", "*.js"),
    ("templates", "*.html"),
    ("ai/static", "*.css"),
    ("ai/static", "*.js"),
    ("ai/templates", "*.html"),
)


def _theme_files():
    return sorted(path for path in THEMES_DIR.iterdir() if path.is_dir())


def _text(theme_dir):
    return "\n".join(part.read_text(encoding="utf-8") for part in sorted(theme_dir.glob("*.css")))


def _tokens(theme_dir):
    return set(re.findall(r"^\s*(--[\w-]+)\s*:", _text(theme_dir), re.M))


def _is_neutral(literal):
    digits = re.findall(r"[\d.]+%?", literal)
    if literal.startswith("#"):
        hexes = literal[1:]
        hexes = "".join(c * 2 for c in hexes) if len(hexes) in (3, 4) else hexes
        return hexes[:6].lower() in ("000000", "ffffff")
    return digits[:3] in (["0", "0", "0"], ["255", "255", "255"])


def _scanned_files():
    for root, pattern in SCANNED:
        for path in (BASE / root).rglob(pattern):
            rel = path.relative_to(BASE).as_posix()
            if "/vendor/" in rel or rel.startswith("static/css/themes/"):
                continue
            yield rel, path


class ThemeRegistryTests(SimpleTestCase):
    def test_every_theme_file_is_registered(self):
        self.assertEqual({t["id"] for t in get_theme_registry()}, {p.name for p in _theme_files()})

    def test_default_theme_exists(self):
        self.assertIn("dark", {t["id"] for t in get_theme_registry()})

    def test_midnight_is_between_dark_and_light(self):
        ids = [t["id"] for t in get_theme_registry()]
        self.assertIn("midnight", ids)
        self.assertLess(ids.index("dark"), ids.index("midnight"))
        self.assertLess(ids.index("midnight"), ids.index("light"))
        self.assertEqual(theme_mode("midnight"), "dark")

    def test_every_theme_declares_mode_icon_and_order(self):
        for theme in get_theme_registry():
            self.assertIn(theme["mode"], ("dark", "light"), theme["id"])
            self.assertTrue(theme["icon"], theme["id"])
            self.assertLess(theme["order"], 1000, theme["id"])

    def test_theme_mode_lookup_falls_back_to_default(self):
        self.assertEqual(theme_mode("light"), "light")
        self.assertEqual(theme_mode("removed-theme"), theme_mode("dark"))

    def test_theme_selector_is_scoped_to_its_own_id(self):
        for path in _theme_files():
            self.assertIn(f'[data-theme="{path.name}"]', _text(path), path.name)


class ThemeCompletenessTests(SimpleTestCase):
    def test_every_theme_defines_every_token(self):
        everything = set().union(*(_tokens(p) for p in _theme_files()))
        for path in _theme_files():
            self.assertEqual(sorted(everything - _tokens(path)), [], f"{path.name} is missing tokens")

    def test_every_theme_name_exists_in_every_language(self):
        for lang in LANGUAGES:
            names = json.loads((BASE / "static" / "i18n" / f"{lang}.json").read_text(encoding="utf-8"))
            for path in _theme_files():
                self.assertTrue(names.get(f"theme_name_{path.name}"), f"{lang}: theme_name_{path.name}")

    def test_theme_script_names_no_theme(self):
        script = (BASE / "static" / "js" / "theme" / "theme.js").read_text(encoding="utf-8")
        for path in _theme_files():
            self.assertNotIn(f'"{path.name}"', script)

    def test_every_full_page_loads_the_shared_theme_head(self):
        for path in (BASE / "templates").rglob("*.html"):
            text = path.read_text(encoding="utf-8")
            if "<html" in text and "partials/theme_" not in text:
                self.fail(f"{path.relative_to(BASE)} does not include the theme head")


class NoHardcodedThemeTests(SimpleTestCase):
    def test_no_colour_literals_outside_theme_files(self):
        found = []
        for rel, path in _scanned_files():
            allowed = ALLOWED_LITERALS.get(rel, set())
            for match in COLOR_LITERAL.finditer(path.read_text(encoding="utf-8")):
                literal = match.group()
                if _is_neutral(literal) or literal.lower() in allowed:
                    continue
                if literal.startswith("hsl") and rel in ALLOWED_GENERATED:
                    continue
                found.append(f"{rel}: {literal}")
        self.assertEqual(found, [])

    def test_no_theme_selectors_outside_theme_files(self):
        found = []
        for rel, path in _scanned_files():
            if rel.endswith(".css") and THEME_SELECTOR.search(path.read_text(encoding="utf-8")):
                found.append(rel)
        self.assertEqual(found, [])


class NewThemeIsPickedUpTests(TestCase):
    def test_a_new_theme_file_is_discovered_and_applied(self):
        source = _text(THEMES_DIR / "dark")
        source = source.replace('[data-theme="dark"]', '[data-theme="zz-test"]')
        source = re.sub(r"--theme-order:\s*\d+", "--theme-order: 99", source)
        with tempfile.TemporaryDirectory() as extra:
            themes = Path(extra) / "css" / "themes"
            themes.mkdir(parents=True)
            (themes / "zz-test.css").write_text(source, encoding="utf-8")
            with override_settings(STATICFILES_DIRS=[extra, BASE / "static"]):
                self.assertEqual(get_theme_registry()[-1]["id"], "zz-test")
                page = Client(HTTP_HOST="localhost").get("/accounts/login/").content.decode()
                self.assertIn("zz-test.css", page)
                self.assertIn('"id": "zz-test"', page)
            self.assertNotIn("zz-test", {t["id"] for t in get_theme_registry()})
