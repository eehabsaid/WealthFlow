"""Lavender Mist (daylight) and Lavender Mist Nightfall: discovery, palette, contrast and per-user use."""

import json
import re
from pathlib import Path

from django.conf import settings
from django.contrib.auth import get_user_model
from django.test import Client, SimpleTestCase, TestCase

from core.models import UserProfile
from core.services.themes import export_colors, get_theme_registry, theme_mode, theme_values

DAY, NIGHT = "lavender-mist", "lavender-mist-nightfall"
THEMES_DIR = Path(settings.BASE_DIR) / "static" / "css" / "themes"


def _lum(value):
    value = value.lstrip("#")
    value = "".join(c * 2 for c in value) if len(value) == 3 else value
    parts = [int(value[i : i + 2], 16) / 255 for i in (0, 2, 4)]
    parts = [p / 12.92 if p <= 0.03928 else ((p + 0.055) / 1.055) ** 2.4 for p in parts]
    return 0.2126 * parts[0] + 0.7152 * parts[1] + 0.0722 * parts[2]


def contrast(a, b):
    high, low = sorted((_lum(a), _lum(b)), reverse=True)
    return (high + 0.05) / (low + 0.05)


def _signed_in(username, theme):
    user = get_user_model().objects.create_user(username, f"{username}@example.com", "pw-12345-Ab")
    UserProfile.objects.update_or_create(user=user, defaults={"onboarding_completed": True, "preferred_theme": theme})
    client = Client(HTTP_HOST="localhost")
    client.force_login(user)
    return user, client


class LavenderDiscoveryTests(SimpleTestCase):
    def test_both_themes_are_discovered_in_order_after_the_existing_three(self):
        ids = [t["id"] for t in get_theme_registry()]
        self.assertEqual(ids[:5], ["dark", "midnight", "light", DAY, NIGHT])

    def test_modes_and_metadata(self):
        self.assertEqual(theme_mode(DAY), "light")
        self.assertEqual(theme_mode(NIGHT), "dark")
        for theme in get_theme_registry():
            if theme["id"] in (DAY, NIGHT):
                self.assertTrue(theme["icon"])
                self.assertEqual(len(theme["urls"]), 6)

    def test_each_theme_folder_holds_the_six_files(self):
        names = ["1-base.css", "2-components.css", "3-pages-and-state.css", "4-palette.css", "5-export.css", "6-income-sources.css"]
        for theme_id in (DAY, NIGHT):
            self.assertEqual(sorted(p.name for p in (THEMES_DIR / theme_id).glob("*.css")), names)
            for name in names:
                self.assertLessEqual(len((THEMES_DIR / theme_id / name).read_text().splitlines()), 200)

    def test_the_requested_palette_is_used(self):
        day, night = theme_values(DAY), theme_values(NIGHT)
        self.assertEqual((day["bg-primary"], day["bg-secondary"], day["text-primary"]), ("#f5f1fa", "#eae2f5", "#352b43"))
        self.assertEqual((night["bg-primary"], night["bg-secondary"], night["bg-card"]), ("#171420", "#211b2b", "#30263d"))
        self.assertEqual((night["accent-primary"], night["text-primary"]), ("#b99bd8", "#e8ddf2"))

    def test_text_and_actions_are_readable(self):
        for theme_id, surfaces in ((DAY, ("bg-primary", "bg-secondary", "bg-card", "bg-tertiary")), (NIGHT, ("bg-primary", "bg-secondary", "bg-card", "bg-tertiary"))):
            v = theme_values(theme_id)
            for surface in surfaces:
                for text in ("text-primary", "text-secondary", "text-muted", "accent-primary"):
                    self.assertGreaterEqual(contrast(v[text], v[surface]), 4.5, f"{theme_id}: {text} on {surface}")
            self.assertGreaterEqual(contrast(v["text-inverse"], v["accent-primary"]), 4.5, f"{theme_id}: button text")
            self.assertGreaterEqual(contrast(v["text-inverse"], v["accent-hover"]), 4.5, f"{theme_id}: hovered button text")

    def test_every_theme_name_is_translated_and_arabic_is_arabic(self):
        for lang in ("en", "ar", "fr", "de"):
            names = json.loads((Path(settings.BASE_DIR) / "static" / "i18n" / f"{lang}.json").read_text(encoding="utf-8"))
            for theme_id in (DAY, NIGHT):
                self.assertTrue(names[f"theme_name_{theme_id}"])
        ar = json.loads((Path(settings.BASE_DIR) / "static" / "i18n" / "ar.json").read_text(encoding="utf-8"))
        self.assertTrue(re.search(r"[\u0600-\u06ff]", ar[f"theme_name_{DAY}"]))


class LavenderExportPaletteTests(SimpleTestCase):
    def test_export_palette_is_complete_and_printable(self):
        reference = set(export_colors("light"))
        for theme_id in (DAY, NIGHT):
            colors = export_colors(theme_id)
            self.assertEqual(set(colors), reference)
            self.assertGreaterEqual(contrast("#" + colors["on-brand"], "#" + colors["brand"]), 7, theme_id)
            for surface in ("zebra", "card", "total-bg", "grid"):
                self.assertGreaterEqual(contrast("#" + colors["ink"], "#" + colors[surface]), 7, f"{theme_id} ink on {surface}")
                self.assertGreaterEqual(contrast("#" + colors["muted"], "#" + colors[surface]), 4.5, f"{theme_id} muted on {surface}")
            self.assertGreaterEqual(contrast("#" + colors["ink"], "#ffffff"), 7)

    def test_income_source_colors_are_distinct(self):
        for theme_id in (DAY, NIGHT):
            values = [v for k, v in theme_values(theme_id).items() if k.startswith("income-")]
            self.assertEqual(len(values), len(set(values)), theme_id)


class LavenderPerUserTests(TestCase):
    def _save(self, client, value):
        return client.post("/api/settings/", json.dumps({"key": "active_theme", "value": value}), content_type="application/json")

    def test_choice_is_saved_on_the_profile_and_restored_in_a_new_session(self):
        user, client = _signed_in("lav_user", "")
        for theme_id in (DAY, NIGHT):
            self.assertEqual(self._save(client, theme_id).status_code, 200)
            self.assertEqual(UserProfile.objects.get(user=user).preferred_theme, theme_id)
            again = Client(HTTP_HOST="localhost")
            again.force_login(user)
            self.assertIn(f'data-theme="{theme_id}"', again.get("/").content.decode())
            self.assertEqual(again.get("/api/settings/").json()["settings"]["active_theme"], theme_id)

    def test_two_users_in_one_browser_never_share_a_theme(self):
        _, first = _signed_in("lav_one", NIGHT)
        _, second = _signed_in("lav_two", DAY)
        self.assertIn(f'"active": "{NIGHT}"', first.get("/").content.decode())
        self.assertIn(f'"active": "{DAY}"', second.get("/").content.decode())
        self.assertIn('"active": ""', Client(HTTP_HOST="localhost").get("/accounts/login/").content.decode())

    def test_existing_themes_still_save(self):
        user, client = _signed_in("lav_old", "")
        for theme_id in ("dark", "midnight", "light"):
            self.assertEqual(self._save(client, theme_id).status_code, 200)
            self.assertEqual(UserProfile.objects.get(user=user).preferred_theme, theme_id)
