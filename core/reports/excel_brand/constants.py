"""Brand constants of the Excel export. Colours come from the user's theme (static/css/themes/*.css, `--export-*`)."""

from core.reports.theme_palette import argb

WHITE = "FFFFFFFF"
FONT = "Arial"

FMT_NUM = "#,##0.00"
FMT_DATE = "dd-mmm-yyyy"
FMT_PCT = "0.00%"



def fill_map():
    """Legacy fills used by the older builders -> brand fills."""
    return {"FF000000": argb("brand"), "FF1F497D": argb("brand-line"), "FF203864": argb("brand")}


def tab_colors():
    from core.services.themes import theme_values

    values = theme_values()
    return {
        "summary": argb("brand")[2:],
        "employer": argb("accent")[2:],
        "reference": values["accent-amber"].lstrip("#").upper(),
        "money": values["accent-emerald"].lstrip("#").upper(),
        "expenses": values["accent-rose"].lstrip("#").upper(),
    }


MAX_COL_WIDTH = 46
MIN_COL_WIDTH = 11
