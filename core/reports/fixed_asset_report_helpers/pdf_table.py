# pyright: reportMissingTypeStubs=false, reportPrivateUsage=false, reportUnknownParameterType=false, reportUnknownArgumentType=false, reportUnknownLambdaType=false, reportUnknownVariableType=false, reportUnknownMemberType=false, reportMissingParameterType=false, reportIncompatibleMethodOverride=false, reportOptionalMemberAccess=false, reportRedeclaration=false, reportAssignmentType=false
"""Wrapped, theme-styled ReportLab tables and KPI cards for the Fixed Assets PDF report."""

from reportlab.lib.units import cm
from reportlab.platypus import Paragraph, Spacer, Table, TableStyle

from core.reports.fixed_asset_report_helpers.pdf_theme import (
    CONTENT_WIDTH,
    fixed_asset_pdf_paragraph,
    fixed_asset_pdf_styles,
)
from core.reports.theme_palette import pdf_color


def fixed_asset_pdf_table(
    rows,
    col_widths,
    font_name=None,
    header=False,
    styles=None,
    rtl=False,
    numeric_cols=(),
    label_col=None,
):
    if styles is None:
        styles = fixed_asset_pdf_styles("ar" if rtl else "en", font_name or "Helvetica", font_name or "Helvetica")
    rtl = rtl or bool(styles.get("rtl"))
    numeric_cols = set(numeric_cols)
    has_header = header and bool(rows)
    formatted_rows = []
    for row_index, row in enumerate(rows):
        formatted_row = []
        for col_index, item in enumerate(row):
            if isinstance(item, Paragraph):
                formatted_row.append(item)
                continue
            if has_header and row_index == 0:
                style = styles["head_end"] if col_index in numeric_cols else styles["head"]
            elif label_col is not None and col_index == label_col:
                style = styles["cell_label"]
            elif col_index in numeric_cols:
                style = styles["cell_end"]
            else:
                style = styles["cell_text"]
            formatted_row.append(fixed_asset_pdf_paragraph(item, style))
        formatted_rows.append(list(reversed(formatted_row)) if rtl else formatted_row)

    display_widths = list(reversed(col_widths)) if rtl else list(col_widths)
    body_start = 1 if has_header else 0
    style = TableStyle(
        [
            ("VALIGN", (0, 0), (-1, -1), "TOP"),
            ("LEFTPADDING", (0, 0), (-1, -1), 5.5),
            ("RIGHTPADDING", (0, 0), (-1, -1), 5.5),
            ("TOPPADDING", (0, 0), (-1, -1), 4.5),
            ("BOTTOMPADDING", (0, 0), (-1, -1), 4.5),
            ("GRID", (0, 0), (-1, -1), 0.4, pdf_color("border")),
            ("ROWBACKGROUNDS", (0, body_start), (-1, -1), [pdf_color("on-brand"), pdf_color("zebra")]),
        ]
    )
    if has_header:
        style.add("BACKGROUND", (0, 0), (-1, 0), pdf_color("brand"))
        style.add("TOPPADDING", (0, 0), (-1, 0), 5.5)
        style.add("BOTTOMPADDING", (0, 0), (-1, 0), 5.5)
        style.add("LINEBELOW", (0, 0), (-1, 0), 1.2, pdf_color("accent"))
    table = Table(formatted_rows, colWidths=display_widths, repeatRows=1 if has_header else 0)
    table.setStyle(style)
    return table


def fixed_asset_pdf_kpi_cards(items, styles, rtl=False):
    cards = []
    for label, value in items:
        cards.append(
            [
                fixed_asset_pdf_paragraph(label, styles["kpi_label"]),
                Spacer(1, 0.08 * cm),
                fixed_asset_pdf_paragraph(value, styles["kpi_value"]),
            ]
        )
    row = list(reversed(cards)) if rtl else cards
    width = CONTENT_WIDTH / len(row) if row else CONTENT_WIDTH
    table = Table([row], colWidths=[width] * len(row))
    table.setStyle(
        TableStyle(
            [
                ("BACKGROUND", (0, 0), (-1, -1), pdf_color("card")),
                ("LINEABOVE", (0, 0), (-1, 0), 2.5, pdf_color("accent")),
                ("BOX", (0, 0), (-1, -1), 0.5, pdf_color("border")),
                ("LINEAFTER", (0, 0), (-2, 0), 0.5, pdf_color("border")),
                ("TOPPADDING", (0, 0), (-1, -1), 10),
                ("BOTTOMPADDING", (0, 0), (-1, -1), 10),
                ("LEFTPADDING", (0, 0), (-1, -1), 12),
                ("RIGHTPADDING", (0, 0), (-1, -1), 12),
                ("VALIGN", (0, 0), (-1, -1), "TOP"),
            ]
        )
    )
    return table
