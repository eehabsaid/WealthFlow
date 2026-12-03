"""The whole journey: deep walk, records by hand, then every language, theme and screen size."""

import os

from tests.core.test_context import e2e_base_url
from tests.human.account import create_tester
from tests.human.session import Session
from tests.human.specs import run_all_crud
from tests.human.sweep import check, sweep_pages

LANGUAGES = ("en", "ar", "fr", "de")
THEMES = ("dark", "light")
# name: (width, height, touch phone/tablet)
VIEWPORTS = {
    "small-phone": (360, 740, True),
    "phone": (430, 932, True),
    "phone-landscape": (844, 390, True),
    "tablet": (768, 1024, True),
    "laptop": (1280, 720, False),
    "desktop": (1440, 900, False),
    "wide": (2560, 1440, False),
}


def _viewports():
    wanted = os.environ.get("WEALTHFLOW_HUMAN_VIEWPORTS")
    return [v for v in wanted.split(",") if v in VIEWPORTS] if wanted else list(VIEWPORTS)


def _sign_in_screen(session):
    check(session, "signed in, first screen")


def test_human_journey(ctx, reporter, screenshot_logger):
    credentials = create_tester()
    base = e2e_base_url()

    def open_session(viewport):
        width, height, touch = VIEWPORTS[viewport]
        return Session(ctx.browser, base, credentials, reporter, screenshot_logger, (width, height), mobile=touch)

    first = open_session("desktop")
    first.human.language("en")
    first.human.theme("dark")
    _sign_in_screen(first)
    sweep_pages(first, "desktop en dark", deep=True)
    run_all_crud(first)
    first.close()

    for viewport in _viewports():
        session = open_session(viewport)
        for lang in LANGUAGES:
            session.human.language(lang)
            session.lang = lang
            for theme in THEMES:
                session.human.theme(theme)
                print(f"  [HUMAN] {viewport} {lang} {theme}", flush=True)
                sweep_pages(session, f"{viewport} {lang} {theme}", deep=False)
        session.human.language("en")
        session.close()
