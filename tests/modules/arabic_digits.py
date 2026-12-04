"""
WealthFlow QA Module — Arabic number & month localization (display only).
Verifies in the real browser that the UI language (not the OS locale) decides the digit script:
 1. Arabic UI -> money KPIs on the Balance page render with Arabic-Indic digits (٠-٩) and no Western digits.
 2. English UI -> the same KPIs render with Western digits and no Arabic-Indic digits (other languages unchanged).
Display-only verification: no data is created or changed.
"""

import re

from tests.modules.arabic_digits_screens import sweep_screens

ARABIC_DIGIT = re.compile(r"[\u0660-\u0669]")
WESTERN_DIGIT = re.compile(r"[0-9]")


def _step(reporter, shots, page, name, ok, detail, tab):
    shot = shots.capture(page, "arabic_digits", tab, "none", "view", "ok" if ok else "fail")
    reporter.add_step(name, "Arabic Digits", "PASS" if ok else "FAIL", detail, screenshot_path=shot)


def _money_texts(page):
    return page.eval_on_selector_all(
        "#bal-pane-overview .num-fmtmoney",
        "els => els.map(e => (e.childNodes[0] ? e.childNodes[0].textContent : e.textContent).trim())"
        ".filter(t => t && t !== '-')",
    )


def test_arabic_digits_module(context, reporter, screenshot_logger):
    reporter.pages_visited.add("Arabic Digits")
    page = context.page
    try:
        # --- Arabic UI: digits must be Arabic-Indic ---
        context.set_language("ar")
        context.goto_route("#balance")
        page.wait_for_timeout(2500)
        texts = _money_texts(page)
        with_ar = [t for t in texts if ARABIC_DIGIT.search(t)]
        western = [t for t in texts if WESTERN_DIGIT.search(t)]
        _step(
            reporter,
            screenshot_logger,
            page,
            "Arabic UI: Balance money KPIs use Arabic-Indic digits",
            bool(texts) and len(with_ar) > 0 and not western,
            f"checked={len(texts)} arabic={len(with_ar)} western={western[:3]}",
            "ar_balance",
        )

        sweep_screens(
            context,
            lambda name, ok, detail, tab: _step(reporter, screenshot_logger, page, name, ok, detail, tab),
        )

        # --- English UI: digits must be Western (other languages unchanged) ---
        context.set_language("en")
        context.goto_route("#balance")
        page.wait_for_timeout(2500)
        texts_en = _money_texts(page)
        western_en = [t for t in texts_en if WESTERN_DIGIT.search(t)]
        arabic_en = [t for t in texts_en if ARABIC_DIGIT.search(t)]
        _step(
            reporter,
            screenshot_logger,
            page,
            "English UI: Balance money KPIs use Western digits (unchanged)",
            bool(texts_en) and len(western_en) > 0 and not arabic_en,
            f"checked={len(texts_en)} western={len(western_en)} arabic={arabic_en[:3]}",
            "en_balance",
        )
    except Exception as ex:
        _step(reporter, screenshot_logger, page, "Arabic digits module", False, f"Exception: {ex}", "error")
    finally:
        context.set_language("en")
