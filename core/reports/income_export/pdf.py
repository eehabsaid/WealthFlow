"""Income Analytics PDF export (reportlab, A4): header band, KPI cards, sources, grouped breakdown; mirrored for Arabic."""
import datetime
from io import BytesIO

from django.http import HttpResponse
from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib.units import cm
from reportlab.platypus import Paragraph, SimpleDocTemplate, Spacer, Table, TableStyle

from ai.services.exports.arabic_digits import pdf_arabic_digits
from core.reports.income_export.context import income_export_context, income_filename
from core.reports.income_export.pdf_result import result_tables
from core.reports.theme_palette import pdf_color
from core.reports.income_export.pdf_layout import WIDTH, Layout, txt
from core.reports.pdf_font_utils import get_arabic_pdf_font

MARGIN = 1.6 * cm


def _header(lay, ctx):
    t, d = ctx["t"], ctx["data"]
    side = 2 if lay.rtl else 0
    brand = ParagraphStyle("b", fontName=lay.bold, fontSize=9, leading=12, textColor=colors.HexColor("#8fb4ff"), alignment=side)
    title = ParagraphStyle("t", fontName=lay.bold, fontSize=20, leading=24, textColor=colors.white, alignment=side)
    sub = ParagraphStyle("s", fontName=lay.font, fontSize=9.5, leading=13, textColor=colors.HexColor("#c9d8f5"), alignment=side)
    basis = t.get("income_gross", "Gross") if d["basis"] == "gross" else t.get("income_net", "Net (paid)")
    meta = [
        f"{t.get('income_period', 'Period')}: {' vs '.join(ctx['labels'])}",
        f"{t.get('income_basis', 'Salary basis')}: {basis}  ·  {ctx['base_code']}",
        f"{t.get('income_generated', 'Generated')}: {datetime.date.today().isoformat()}",
    ]
    cell = [Paragraph(txt("WealthFlow"), brand), Paragraph(txt(t.get("income_title", "Income Analytics")), title), Spacer(1, 4)]
    cell += [Paragraph(txt(m), sub) for m in meta]
    band = Table([[cell]], colWidths=[WIDTH])
    band.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, -1), pdf_color("brand")),
        ("LINEBELOW", (0, 0), (-1, -1), 3, pdf_color("accent")),
        ("TOPPADDING", (0, 0), (-1, -1), 14), ("BOTTOMPADDING", (0, 0), (-1, -1), 14),
        ("LEFTPADDING", (0, 0), (-1, -1), 16), ("RIGHTPADDING", (0, 0), (-1, -1), 16),
    ]))
    return band


def _gross_note(lay, ctx):
    style = ParagraphStyle("g", fontName=lay.font, fontSize=8.5, leading=11, textColor=colors.HexColor("#8a5a00"),
                           backColor=colors.HexColor("#fff4d6"), borderPadding=6, alignment=2 if lay.rtl else 0)
    return Paragraph(txt(ctx["t"].get("income_gross_note", "")), style)


def page_label(t, page):
    """Footer page label, shaped for Arabic."""
    return txt(f"{t.get('income_page', 'Page')} {page}")


def _footer(lay, ctx):
    t = ctx["t"]
    brand = txt(f"WealthFlow · {t.get('income_title', 'Income Analytics')}")

    def draw(canvas, doc):
        canvas.saveState()
        canvas.setStrokeColor(colors.HexColor("#d7e0ef"))
        canvas.line(MARGIN, 1.15 * cm, A4[0] - MARGIN, 1.15 * cm)
        canvas.setFont(lay.font, 8)
        canvas.setFillColor(pdf_color("muted"))
        page = page_label(t, doc.page)
        start, end = (page, brand) if lay.rtl else (brand, page)
        canvas.drawString(MARGIN, 0.75 * cm, start)
        canvas.drawRightString(A4[0] - MARGIN, 0.75 * cm, end)
        canvas.restoreState()

    return draw


def income_pdf_response(user, query):
    ctx = income_export_context(user, query)
    t, d = ctx["t"], ctx["data"]
    font, bold = get_arabic_pdf_font()
    lay = Layout(t, font, bold, ctx["rtl"])
    buf = BytesIO()
    doc = SimpleDocTemplate(buf, pagesize=A4, title=t.get("income_title", "Income Analytics"), author="WealthFlow",
                            leftMargin=MARGIN, rightMargin=MARGIN, topMargin=1.3 * cm, bottomMargin=1.6 * cm)
    story = [_header(lay, ctx), Spacer(1, 0.45 * cm)]
    if d.get("salary_gross_missing"):
        story += [_gross_note(lay, ctx), Spacer(1, 0.35 * cm)]
    story += [lay.kpis(d, ctx["labels"]), Spacer(1, 0.2 * cm)]
    story += [Paragraph(txt(t.get("income_sources", "Income sources")), lay.st_h), lay.sources(d, ctx["labels"])]
    story += [Paragraph(txt(t.get("income_result_title", "Income, expenses and net result")), lay.st_h), *result_tables(lay, d, ctx["labels"])]
    if d["groups"]:
        story += [Paragraph(txt(t.get("income_breakdown", "Detailed breakdown")), lay.st_h), lay.breakdown(d, ctx["labels"])]
    else:
        story += [Spacer(1, 0.4 * cm), Paragraph(txt(t.get("income_no_data", "No income recorded for this selection")), lay.st_h)]
    footer = _footer(lay, ctx)
    with pdf_arabic_digits(ctx["lang"]):
        doc.build(story, onFirstPage=footer, onLaterPages=footer)
    resp = HttpResponse(buf.getvalue(), content_type="application/pdf")
    resp["Content-Disposition"] = 'attachment; filename="%s"' % income_filename(d, ctx["lang"], "pdf")
    return resp
