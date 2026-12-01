"""
section_categories.py
=====================
Category bar chart + breakdown table. One colour per category shared by the chart bar and the table dot column.
"""
from core.reports.generate_report_generator.styles import category_color
from core.reports.pdf_font_utils import process_pdf_text

CHART_MAX = 8


def _ranked(ctx):
    rows = sorted(ctx.cat_totals.items(), key=lambda x: -x[1])
    return rows


def _chart(ctx, rows, width):
    from reportlab.graphics.shapes import Drawing, Rect, String
    from reportlab.lib.units import cm

    shown = rows[:CHART_MAX]
    row_h = 0.62 * cm
    d = Drawing(width, row_h * len(shown) + 0.2 * cm)
    label_w, value_w = 4.6 * cm, 3.0 * cm
    bar_max = width - label_w - value_w
    top = max((v for _, v in shown), default=1) or 1
    for i, (name, val) in enumerate(shown):
        y = d.height - (i + 1) * row_h + 0.12 * cm
        d.add(String(0, y + 0.08 * cm, process_pdf_text(name)[:26], fontName=ctx.pdf_font, fontSize=8.5, fillColor=ctx.colors["navy"]))
        d.add(Rect(label_w, y, max(bar_max * val / top, 1.5), row_h - 0.2 * cm, fillColor=category_color(i), strokeColor=None))
        d.add(String(label_w + max(bar_max * val / top, 1.5) + 4, y + 0.08 * cm, f"{val:,.0f}", fontName=ctx.pdf_font, fontSize=8, fillColor=ctx.colors["grey"]))
    return d


def append_category_section(ctx, pdf_t):
    if not ctx.cat_totals:
        return

    from reportlab.lib.units import cm
    from reportlab.platypus import Paragraph, Spacer, Table, TableStyle

    pal, s = ctx.colors, ctx.styles
    cell = s["cell9"]
    rows = _ranked(ctx)
    ctx.story.append(Paragraph(pdf_t("cat_breakdown", "Expense Breakdown by Category"), s["table_title"]))
    ctx.story.append(_chart(ctx, rows, 17 * cm))
    ctx.story.append(Spacer(1, 0.25 * cm))

    data = [[
        Paragraph("", cell["HL"]),
        Paragraph(pdf_t("category", "Category"), cell["HL"]),
        Paragraph(pdf_t("amount", "Amount"), cell["HR"]),
        Paragraph(pdf_t("pct", "% of Total"), cell["HR"]),
    ]]
    for i, (name, total) in enumerate(rows):
        pct = (total / ctx.total_exp * 100) if ctx.total_exp > 0 else 0
        data.append([
            "", Paragraph(process_pdf_text(name), cell["L"]),
            Paragraph(f"{total:,.2f}", cell["R"]), Paragraph(f"{pct:.1f}%", cell["R"]),
        ])
    data.append(["", Paragraph(pdf_t("total", "TOTAL"), cell["BL"]),
                 Paragraph(f"{ctx.total_exp:,.2f}", cell["BR"]), Paragraph("100%", cell["BR"])])

    widths = [0.5 * cm, 9.5 * cm, 4.2 * cm, 2.8 * cm]
    rtl = ctx.lang == "ar"
    if rtl:
        data = [r[::-1] for r in data]
        widths = widths[::-1]
    table = Table(data, colWidths=widths, repeatRows=1)
    dot_col = 3 if rtl else 0
    style = [
        ("BACKGROUND", (0, 0), (-1, 0), pal["navy"]),
        ("LINEBELOW", (0, 0), (-1, 0), 1.5, pal["blue"]),
        ("ROWBACKGROUNDS", (0, 1), (-1, -2), [pal["white"], pal["zebra"]]),
        ("BACKGROUND", (0, -1), (-1, -1), pal["total_bg"]),
        ("LINEBELOW", (0, 1), (-1, -1), 0.4, pal["border"]),
        ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
        ("TOPPADDING", (0, 0), (-1, -1), 5),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 5),
        ("LEFTPADDING", (0, 0), (-1, -1), 6),
        ("RIGHTPADDING", (0, 0), (-1, -1), 6),
    ]
    for i in range(len(rows)):
        r = i + 1
        style.append(("BACKGROUND", (dot_col, r), (dot_col, r), category_color(i) if i < CHART_MAX else category_color(0, True)))
    table.setStyle(TableStyle(style))
    ctx.story.append(table)
    ctx.story.append(Spacer(1, 0.3 * cm))
