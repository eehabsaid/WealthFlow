"""period_text.py -- human period line shown in the PDF header band (e.g. 01 Nov 2026 to 30 Nov 2026)."""
import calendar
import datetime

from core.reports.pdf_font_utils import process_pdf_text


def period_text(ctx):
    if ctx.rtype == "monthly":
        start = datetime.date(ctx.year, ctx.month, 1)
        end = datetime.date(ctx.year, ctx.month, calendar.monthrange(ctx.year, ctx.month)[1])
    elif ctx.rtype == "yearly":
        start, end = datetime.date(ctx.year, 1, 1), datetime.date(ctx.year, 12, 31)
    else:
        start, end = datetime.date.fromisoformat(ctx.start_date), datetime.date.fromisoformat(ctx.end_date)
    joiner = ctx.t.get("to", "to")
    text = f"{start:%d/%m/%Y} {joiner} {end:%d/%m/%Y}"
    return process_pdf_text(text) if ctx.lang == "ar" else text
