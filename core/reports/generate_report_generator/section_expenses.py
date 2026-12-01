"""
section_expenses.py
===================
Full-width "Expense Entries" table: wrapped descriptions (no truncation), header repeated on every page.
"""
from core.reports.pdf_font_utils import process_pdf_text
from core.utils.date_formatter import format_date

COL_CM = [2.4, 3.3, 6.2, 2.6, 2.5]  # = 17 cm, same width as every other table


def append_expense_section(ctx, pdf_t):
    if not ctx.expenses:
        return

    from xml.sax.saxutils import escape

    from reportlab.lib.units import cm
    from reportlab.platypus import Paragraph, Table, TableStyle

    pal, s = ctx.colors, ctx.styles
    cell = s["cell8"]
    ctx.story.append(Paragraph(pdf_t("expense_entries", "Expense Entries"), s["table_title"]))

    head = [
        Paragraph(pdf_t("date", "Date"), cell["HL"]),
        Paragraph(pdf_t("category", "Category"), cell["HL"]),
        Paragraph(pdf_t("description", "Description"), cell["HL"]),
        Paragraph(pdf_t("method", "Method"), cell["HL"]),
        Paragraph(pdf_t("amount", "Amount"), cell["HR"]),
    ]
    data = [head]
    for e in sorted(ctx.expenses, key=lambda x: x.date):
        data.append([
            Paragraph(format_date(e.date, ctx.lang), cell["L"]),
            Paragraph(escape(process_pdf_text(e.category.name if e.category else "-")), cell["L"]),
            Paragraph(escape(process_pdf_text(e.description or "-")), cell["L"]),
            Paragraph(escape(process_pdf_text(e.payment_method or "-")), cell["L"]),
            Paragraph(f"{float(e.amount):,.2f}", cell["R"]),
        ])
    widths = [w * cm for w in COL_CM]
    if ctx.lang == "ar":
        data = [r[::-1] for r in data]
        widths = widths[::-1]
    table = Table(data, colWidths=widths, repeatRows=1)
    table.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, 0), pal["navy"]),
        ("LINEBELOW", (0, 0), (-1, 0), 1.5, pal["blue"]),
        ("ROWBACKGROUNDS", (0, 1), (-1, -1), [pal["white"], pal["zebra"]]),
        ("LINEBELOW", (0, 1), (-1, -1), 0.3, pal["border"]),
        ("VALIGN", (0, 0), (-1, -1), "TOP"),
        ("TOPPADDING", (0, 0), (-1, -1), 4),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 4),
        ("LEFTPADDING", (0, 0), (-1, -1), 5),
        ("RIGHTPADDING", (0, 0), (-1, -1), 5),
    ]))
    ctx.story.append(table)
