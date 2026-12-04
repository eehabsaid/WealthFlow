"""Shared backend digit/number localization for the Arabic UI (display only).

Western digits are always stored and computed; these helpers only rewrite the
digits of a string for display when the UI language is Arabic. They touch ASCII
0-9 only, so letters, currency codes, URLs, code and other scripts are left alone.
"""

from __future__ import annotations

_AR_DIGITS = str.maketrans("0123456789", "٠١٢٣٤٥٦٧٨٩")
_EXT_TO_ASCII = str.maketrans("٠١٢٣٤٥٦٧٨٩۰۱۲۳۴۵۶۷۸۹", "01234567890123456789")


def ui_lang(lang: str | None = None) -> str:
    """The UI language: the explicit one, else the active app setting, else 'en'."""
    if lang:
        return lang
    try:
        from core.models.settings import AppSettings

        return AppSettings.get("active_language", "en") or "en"
    except Exception:
        return "en"


def is_arabic(lang: str | None = None) -> bool:
    return (lang or ui_lang()) == "ar"


def localize_digits(value, lang: str | None = None) -> str:
    """Western digits -> Arabic-Indic when the UI is Arabic, else unchanged."""
    if value is None:
        return ""
    s = str(value)
    if not is_arabic(lang):
        return s
    return s.translate(_AR_DIGITS)


def to_western_digits(value):
    """Arabic-Indic (٠-٩) and extended-Arabic (۰-۹) digits -> ASCII 0-9. Everything else unchanged."""
    if value is None:
        return value
    return str(value).translate(_EXT_TO_ASCII)


def fmt_number(n, lang: str | None = None, digits: int = 2) -> str:
    """A plain number with a fixed decimal count: Arabic digits when the UI is Arabic, else Western."""
    if n is None:
        return "-"
    s = f"{float(n):,.{digits}f}"
    return localize_digits(s, lang)


def fmt_pct(n, lang: str | None = None, digits: int = 1) -> str:
    """A percentage: Arabic digits + ٪ when the UI is Arabic, else Western digits + %."""
    if n is None:
        return "-"
    s = f"{float(n):,.{digits}f}"
    s = localize_digits(s, lang)
    return s + ("٪" if is_arabic(lang) else "%")
