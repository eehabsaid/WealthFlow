# pyright: reportMissingTypeStubs=false
"""
Fixed-asset report helpers: queryset/context building, value
formatting, and PDF table/story construction.

Split into a package (200-line rule):
  - context.py   : queryset, context, display_value, label, user_text
  - pdf_theme.py : theme-token PDF styles, text wrapping, column widths
  - pdf_table.py : wrapped PDF tables and KPI cards
  - pdf_decor.py : PDF header, continuation header and numbered footer
  - pdf_story.py : build_fixed_asset_pdf_story
  - __init__.py (this file) : umbrella re-export, preserving the exact
    import surface consumers already depend on (report_generators.py,
    fixed_asset_pdf_report_generator.py, fixed_asset_excel_report_generator/*.py)
"""

from core.reports.fixed_asset_report_helpers.context import (
    fixed_asset_report_queryset,
    fixed_asset_report_context,
    fixed_asset_display_value,
    fixed_asset_report_label,
    fixed_asset_user_text,
)
from core.reports.fixed_asset_report_helpers.pdf_decor import (
    fixed_asset_pdf_canvas_class,
    fixed_asset_pdf_header,
)
from core.reports.fixed_asset_report_helpers.pdf_story import (
    build_fixed_asset_pdf_story,
)
from core.reports.fixed_asset_report_helpers.pdf_table import (
    fixed_asset_pdf_kpi_cards,
    fixed_asset_pdf_table,
)
from core.reports.fixed_asset_report_helpers.pdf_theme import (
    CONTENT_WIDTH,
    DETAIL_WIDTHS,
    FURNITURE_WIDTHS,
    LEDGER_WIDTHS,
    PAGE_MARGIN,
    VALUATION_WIDTHS,
    fixed_asset_pdf_markup,
    fixed_asset_pdf_paragraph,
    fixed_asset_pdf_styles,
    fixed_asset_pdf_text,
)

__all__ = [
    "fixed_asset_report_queryset",
    "fixed_asset_report_context",
    "fixed_asset_display_value",
    "fixed_asset_report_label",
    "fixed_asset_user_text",
    "fixed_asset_pdf_table",
    "build_fixed_asset_pdf_story",
    "fixed_asset_pdf_kpi_cards",
    "fixed_asset_pdf_header",
    "fixed_asset_pdf_canvas_class",
    "fixed_asset_pdf_styles",
    "fixed_asset_pdf_paragraph",
    "fixed_asset_pdf_markup",
    "fixed_asset_pdf_text",
    "CONTENT_WIDTH",
    "DETAIL_WIDTHS",
    "FURNITURE_WIDTHS",
    "LEDGER_WIDTHS",
    "PAGE_MARGIN",
    "VALUATION_WIDTHS",
]
