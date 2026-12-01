"""
section_summary.py
==================
KPI card row (Income, Expenses, Net savings, Savings rate). The title/period live in the page header band.
"""
from core.reports.report_context import get_report_base_code


def append_cover_and_summary(ctx, pdf_t):
    from reportlab.lib.units import cm
    from reportlab.platypus import Paragraph, Spacer, Table, TableStyle
    from reportlab.lib.styles import ParagraphStyle

    pal, s = ctx.colors, ctx.styles
    ctx.story.append(Spacer(1, 1.7 * cm))

    net_color = pal["green"] if ctx.net_sav >= 0 else pal["red"]
    value = s["kpi_value"]
    net_style = ParagraphStyle("KpiNet", parent=value, textColor=net_color)
    base = get_report_base_code()
    cards = [
        (pdf_t("total_income", "Total Income"), f"{ctx.total_inc:,.2f}", value, base),
        (pdf_t("total_expenses", "Total Expenses"), f"{ctx.total_exp:,.2f}", value, base),
        (pdf_t("net_savings", "Net Savings"), f"{ctx.net_sav:,.2f}", net_style, base),
        (pdf_t("savings_rate", "Savings Rate"), f"{ctx.sav_rate:.1f}%", net_style, ""),
    ]
    if ctx.lang == "ar":
        cards = cards[::-1]
    inner = [("LEFTPADDING", (0, 0), (-1, -1), 0), ("RIGHTPADDING", (0, 0), (-1, -1), 0), ("TOPPADDING", (0, 0), (-1, -1), 1), ("BOTTOMPADDING", (0, 0), (-1, -1), 1)]
    cells = [
        Table([[Paragraph(l, s["kpi_label"])], [Paragraph(v, st)], [Paragraph(u, s["kpi_label"])]], colWidths=[3.8 * cm], style=inner)
        for l, v, st, u in cards
    ]
    kpi = Table([cells], colWidths=[4.25 * cm] * 4)
    style = [
        ("BOX", (0, 0), (-1, -1), 0.5, pal["border"]),
        ("INNERGRID", (0, 0), (-1, -1), 0.5, pal["border"]),
        ("BACKGROUND", (0, 0), (-1, -1), pal["zebra"]),
        ("VALIGN", (0, 0), (-1, -1), "TOP"),
        ("LEFTPADDING", (0, 0), (-1, -1), 9),
        ("TOPPADDING", (0, 0), (-1, -1), 9),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 9),
    ]
    for c in range(4):
        style.append(("LINEABOVE", (c, 0), (c, 0), 2.5, pal["blue"]))
    kpi.setStyle(TableStyle(style))
    ctx.story.append(kpi)
    ctx.story.append(Spacer(1, 0.3 * cm))
