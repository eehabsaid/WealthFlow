"""
styles.py
=========
Brand colours (mirror the app's dark-blue tokens) and ParagraphStyles shared by every PDF section.
"""

CATEGORY_PALETTE = [
    "#1a6ef5", "#00a574", "#e0a100", "#e0314f", "#7a5af8", "#0e9bb5", "#d9622b", "#5b6ee1",
]
OTHER_COLOR = "#7b93c9"


def build_colors():
    from reportlab.lib import colors

    return {
        "navy": colors.HexColor("#0d1530"),
        "navy_mid": colors.HexColor("#111d3d"),
        "blue": colors.HexColor("#1a6ef5"),
        "border": colors.HexColor("#c9d6f0"),
        "zebra": colors.HexColor("#f3f6fd"),
        "total_bg": colors.HexColor("#e3ebfb"),
        # darker than the UI emerald/rose so they stay legible on a light page
        "green": colors.HexColor("#0a7d55"),
        "red": colors.HexColor("#c9304f"),
        "grey": colors.HexColor("#5f74a6"),
        "white": colors.white,
    }


def category_color(index, is_other=False):
    from reportlab.lib import colors

    if is_other:
        return colors.HexColor(OTHER_COLOR)
    return colors.HexColor(CATEGORY_PALETTE[index % len(CATEGORY_PALETTE)])


def build_styles(pdf_font, lang, palette, pdf_font_bold=None):
    from reportlab.lib.enums import TA_CENTER, TA_LEFT, TA_RIGHT
    from reportlab.lib.styles import ParagraphStyle

    bold = pdf_font_bold or pdf_font
    navy, grey = palette["navy"], palette["grey"]
    start = TA_RIGHT if lang == "ar" else TA_LEFT
    end = TA_LEFT if lang == "ar" else TA_RIGHT

    table_title = ParagraphStyle(
        "TableTitle", fontName=bold, fontSize=13, textColor=navy, spaceBefore=14, spaceAfter=6,
        alignment=start, leading=16,
    )

    def cell_set(size, suffix=""):
        lead = size + 3
        mk = lambda n, font, color, al: ParagraphStyle(  # noqa: E731
            f"{n}{suffix}", fontName=font, fontSize=size, leading=lead, textColor=color, alignment=al
        )
        return {
            "L": mk("CellL", pdf_font, navy, start),
            "R": mk("CellR", pdf_font, navy, end),
            "HL": mk("CellHL", bold, palette["white"], start),
            "HR": mk("CellHR", bold, palette["white"], end),
            "BL": mk("CellBL", bold, navy, start),
            "BR": mk("CellBR", bold, navy, end),
        }

    return {
        "table_title": table_title,
        "kpi_label": ParagraphStyle("KpiLabel", fontName=pdf_font, fontSize=8.5, leading=11, textColor=grey, alignment=start),
        "kpi_value": ParagraphStyle("KpiValue", fontName=bold, fontSize=13, leading=17, textColor=navy, alignment=start),
        "cell10": cell_set(10),
        "cell9": cell_set(9, "9"),
        "cell8": cell_set(8.5, "8"),
        "footer": ParagraphStyle("F", fontSize=8, textColor=grey, alignment=TA_CENTER, fontName=pdf_font),
    }
