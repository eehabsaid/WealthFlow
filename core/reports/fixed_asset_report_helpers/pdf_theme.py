# pyright: reportMissingTypeStubs=false, reportPrivateUsage=false, reportUnknownParameterType=false, reportUnknownArgumentType=false, reportUnknownLambdaType=false, reportUnknownVariableType=false, reportUnknownMemberType=false, reportMissingParameterType=false, reportIncompatibleMethodOverride=false, reportOptionalMemberAccess=false, reportRedeclaration=false, reportAssignmentType=false
"""Theme-token styles and safe wrapped text helpers for the Fixed Assets PDF report."""

from xml.sax.saxutils import escape

from reportlab.lib.enums import TA_LEFT, TA_RIGHT
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib.units import cm
from reportlab.platypus import Paragraph

from core.reports.pdf_font_utils import process_pdf_text
from core.reports.theme_palette import pdf_color

PAGE_MARGIN = 1.6 * cm
CONTENT_WIDTH = 17.8 * cm
DETAIL_WIDTHS = [4.6 * cm, 13.2 * cm]
LEDGER_WIDTHS = [2.35 * cm, 3.2 * cm, 2.7 * cm, 9.55 * cm]
FURNITURE_WIDTHS = [2.9 * cm, 2.9 * cm, 2.35 * cm, 2.35 * cm, 7.3 * cm]
VALUATION_WIDTHS = [2.35 * cm, 2.9 * cm, 2.8 * cm, 9.75 * cm]


def fixed_asset_pdf_text(value):
    return process_pdf_text("" if value is None else str(value))


def fixed_asset_pdf_markup(value):
    text = fixed_asset_pdf_text(value).replace("\r\n", "\n").replace("\r", "\n")
    return escape(text).replace("\n", "<br/>")


def fixed_asset_pdf_paragraph(value, style):
    return Paragraph(fixed_asset_pdf_markup(value), style)


def fixed_asset_pdf_styles(lang, font_name, font_name_bold):
    rtl = lang == "ar"
    start = TA_RIGHT if rtl else TA_LEFT
    end = TA_LEFT if rtl else TA_RIGHT

    def make(name, font, size, leading, color, align=start, **extra):
        return ParagraphStyle(
            name,
            fontName=font,
            fontSize=size,
            leading=leading,
            textColor=pdf_color(color),
            alignment=align,
            **extra,
        )

    return {
        "rtl": rtl,
        "hero_brand": make("FixedHeroBrand", font_name_bold, 9, 12, "on-brand"),
        "hero_title": make("FixedHeroTitle", font_name_bold, 20, 24, "on-brand"),
        "hero_meta": make("FixedHeroMeta", font_name, 9.5, 13, "border"),
        "section": make(
            "FixedSection",
            font_name_bold,
            12.5,
            16,
            "brand-line",
            spaceBefore=12,
            spaceAfter=6,
            keepWithNext=1,
        ),
        "subsection": make(
            "FixedSubsection",
            font_name_bold,
            10.5,
            13,
            "brand",
            spaceBefore=8,
            spaceAfter=4,
        ),
        "kpi_label": make("FixedKpiLabel", font_name, 8, 10.5, "muted"),
        "kpi_value": make("FixedKpiValue", font_name_bold, 13, 17, "brand"),
        "head": make("FixedHead", font_name_bold, 8.2, 10.5, "on-brand"),
        "head_end": make("FixedHeadEnd", font_name_bold, 8.2, 10.5, "on-brand", end),
        "cell_label": make("FixedCellLabel", font_name_bold, 8, 10.5, "ink"),
        "cell_text": make("FixedCellText", font_name, 8, 10.5, "ink", splitLongWords=1),
        "cell_end": make("FixedCellEnd", font_name, 8, 10.5, "ink", end, splitLongWords=1),
        "cell_pos": make("FixedCellPos", font_name_bold, 8, 10.5, "positive", end),
        "cell_neg": make("FixedCellNeg", font_name_bold, 8, 10.5, "negative", end),
    }
