"""The theme belongs to the signed-in user, not to the browser."""

import json

from django.contrib.auth import get_user_model
from django.test import Client, TestCase

from core.models import UserProfile
from core.services.themes import DEFAULT_THEME_ID, get_theme_registry, user_theme

OTHER_THEME = next(t["id"] for t in get_theme_registry() if t["id"] != DEFAULT_THEME_ID)


def _signed_in(username):
    user = get_user_model().objects.create_user(username, f"{username}@example.com", "pw-12345-Ab")
    UserProfile.objects.update_or_create(user=user, defaults={"onboarding_completed": True})
    client = Client(HTTP_HOST="localhost")
    client.force_login(user)
    return user, client


def _save(client, value):
    return client.post("/api/settings/", json.dumps({"key": "active_theme", "value": value}), content_type="application/json")


class UserThemeTests(TestCase):
    def test_a_new_user_gets_the_default_theme(self):
        user, _ = _signed_in("fresh")
        self.assertEqual(user_theme(user)["id"], DEFAULT_THEME_ID)

    def test_saving_a_theme_is_stored_on_the_profile_and_returned_by_the_api(self):
        user, client = _signed_in("chooser")
        self.assertEqual(_save(client, OTHER_THEME).status_code, 200)
        self.assertEqual(UserProfile.objects.get(user=user).preferred_theme, OTHER_THEME)
        self.assertEqual(client.get("/api/settings/").json()["settings"]["active_theme"], OTHER_THEME)

    def test_an_unknown_theme_is_rejected(self):
        user, client = _signed_in("typo")
        self.assertEqual(_save(client, "no-such-theme").status_code, 400)
        self.assertEqual(UserProfile.objects.get(user=user).preferred_theme, "")

    def test_a_removed_theme_falls_back_to_the_default(self):
        user, _ = _signed_in("old")
        UserProfile.objects.filter(user=user).update(preferred_theme="removed-theme")
        self.assertEqual(user_theme(user)["id"], DEFAULT_THEME_ID)

    def test_two_users_in_one_browser_each_get_their_own_theme(self):
        _, first = _signed_in("first")
        _save(first, OTHER_THEME)
        page = first.get("/").content.decode()
        self.assertIn(f'<html lang="en" data-theme="{OTHER_THEME}"', page)
        self.assertIn(f'"active": "{OTHER_THEME}"', page)
        _, second = _signed_in("second")
        page = second.get("/").content.decode()
        self.assertIn(f'data-theme="{DEFAULT_THEME_ID}"', page)
        self.assertIn(f'"active": "{DEFAULT_THEME_ID}"', page)

    def test_pages_before_login_have_no_user_theme(self):
        page = Client(HTTP_HOST="localhost").get("/accounts/login/").content.decode()
        self.assertIn('"active": ""', page)
