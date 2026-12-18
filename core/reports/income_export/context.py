"""Shared context for the Income Analytics Excel/PDF exports."""
from core.reports.report_context import set_report_base_code
from core.reports.report_utils import get_translations
from core.services.reports.income_analytics import build_income_analytics
from core.services.reports.income_analytics.periods import parse_months
from core.services.themes import theme_values
from core.services.reports.income_summary_service import MONTH_NAMES
from core.services.shared.base_currency import get_user_base_code

LANGS = ("en", "ar", "fr", "de")


class _SourceColors:
    """`#rrggbb` of an income source in the signed-in user's theme."""

    def __getitem__(self, source_id):
        return theme_values()[f"income-{source_id}"]


SOURCE_COLORS = _SourceColors()


def income_export_context(user, query):
    base_code = get_user_base_code(user)
    set_report_base_code(base_code)
    lang = query.get("lang", "en")
    if lang not in LANGS:
        lang = "en"
    t = get_translations(lang)
    data = build_income_analytics(user, query)
    months = parse_months(query.get("months")) if data["mode"] != "mom" else []
    return {
        "user": user, "lang": lang, "t": t, "data": data, "rtl": lang == "ar",
        "base_code": base_code,
        "labels": income_period_labels(t, data, months),
    }


def _month_name(t, m):
    name = MONTH_NAMES[m - 1]
    return t.get(f"month_{name}", name.title())


def income_period_labels(t, data, months):
    """Localized label of each period: 'December 2025', '2025', or '2025 (Jan, Feb)' with a months filter."""
    labels = []
    for p in data["periods"]:
        if p["month"]:
            labels.append(f"{_month_name(t, p['month'])} {p['year']}")
        elif months:
            short = ", ".join(t.get(f"month_short_{m}", str(m)) for m in months)
            labels.append(f"{p['year']} ({short})")
        else:
            labels.append(str(p["year"]))
    return labels


def income_period_label(data):
    parts = []
    for p in data["periods"]:
        parts.append(str(p["year"]) + (f"-{p['month']:02d}" if p["month"] else ""))
    return "_".join(parts)


def income_filename(data, lang, ext):
    return f"income_{income_period_label(data)}_{lang}.{ext}"


def income_source_label(t, source_id):
    return t.get(f"income_src_{source_id}", source_id)


def income_item_label(t, source_id, key):
    if key.startswith("m") and key[1:].isdigit() and 1 <= int(key[1:]) <= 12:
        return _month_name(t, int(key[1:]))
    if source_id == "cert":
        return f"{t.get('income_cert_no', 'Certificate')} {key}"
    return key
