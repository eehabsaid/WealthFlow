"""
styles.py
=========
Brand colours (taken from the user's theme export tokens) and ParagraphStyles shared by every PDF section.
"""

def build_colors():
    from core.reports.theme_palette import pdf_color
    from reportlab.lib import colors

    return {
        "navy": pdf_color("brand"),
        "navy_mid": pdf_color("brand-mid"),
        "blue": pdf_color("accent"),
        "border": pdf_color("border"),
        "zebra": pdf_color("zebra"),
        "total_bg": pdf_color("total-bg"),
        "green": pdf_color("positive"),
        "red": pdf_color("negative"),
        "grey": pdf_color("neutral"),
        "white": colors.white,
    }


def category_color(index, is_other=False):
    from core.reports.theme_palette import pdf_color

    return pdf_color("cat-other" if is_other else f"cat-{index % 8 + 1}")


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
