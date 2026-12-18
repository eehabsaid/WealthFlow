"""Income Analytics Excel export (openpyxl): Summary, Breakdown and Records sheets; RTL sheets for Arabic."""
from io import BytesIO

from django.http import HttpResponse
from openpyxl import Workbook
from openpyxl.styles import Alignment

from core.reports.excel_formatting_helpers import _f, _fill
from core.reports.theme_palette import argb as theme_argb
from ai.services.exports.arabic_digits import localize_workbook
from core.reports.income_export.context import (
    SOURCE_COLORS,
    income_export_context,
    income_filename,
    income_item_label,
    income_source_label,
)
from core.reports.income_export.excel_years import years_sheet
from core.reports.income_export.excel_style import (
    argb,
    delta_color,
    finish,
    header_row,
    put,
    style_row,
    text_on,
    title_band,
)


def _ratio(part, whole):
    return part / whole if whole else 0


def _change(a, b):
    return (b - a) / abs(a) if a else None


def _head(t, ctx, first, comparing):
    if comparing:
        return [first, ctx["labels"][0], ctx["labels"][1], t.get("income_change", "Change"), "%"]
    return [first, t.get("income_count", "Records"), t.get("income_amount", "Amount"), t.get("income_share", "of total")]


def _values(ws, r, comparing, total, a, b, ca, bold=False):
    if comparing:
        col = delta_color(a, b)
        put(ws, r, 2, a, "money", bold)
        put(ws, r, 3, b, "money", bold)
        put(ws, r, 4, b - a, "money", bold, col)
        put(ws, r, 5, _change(a, b), "pct", bold, col)
    else:
        put(ws, r, 2, ca, "count", bold)
        put(ws, r, 3, a, "money", bold)
        put(ws, r, 4, _ratio(a, total), "pct", bold)


def _summary(ws, ctx):
    t, d = ctx["t"], ctx["data"]
    comparing = d["grand"]["total_b"] is not None
    title_band(ws, ctx, 5)
    sa = d["stats_a"]
    total_lbl = t.get("income_total", "Total income")
    kpis = [(f"{total_lbl} · {ctx['labels'][0]}", sa["total"], "money")]
    if comparing:
        tb = d["grand"]["total_b"]
        kpis += [(f"{total_lbl} · {ctx['labels'][1]}", tb, "money"),
                 (t.get("income_change", "Change"), tb - sa["total"], "money"), ("%", _change(sa["total"], tb), "pct")]
    else:
        kpis += [(t.get("income_avg", "Average per month"), _ratio(sa["total"], sa["active_months"]), "money"),
                 (t.get("income_best", "Best month"), sa["best_month_total"] or 0, "money"),
                 (t.get("income_count", "Records"), sa["records"], "count")]
    sb = d["stats_b"] if comparing else None
    for lbl, key in ((t.get("income_src_expense", "Expenses"), "expense"), (t.get("income_net_result", "Net result"), "net"),
                     (t.get("income_total_saving", "Total saving"), "saving")):
        kpis.append((f"{lbl} · {ctx['labels'][0]}", sa[key], "money"))
        if sb:
            kpis.append((f"{lbl} · {ctx['labels'][1]}", sb[key], "money"))
    row = 5
    for label, value, kind in kpis:
        c = ws.cell(row=row, column=1, value=label)
        c.font, c.fill = _f(bold=True, size=10), _fill(theme_argb("card"))
        put(ws, row, 2, value, kind, bold=True).fill = _fill(theme_argb("card"))
        row += 1
    row += 1
    ws.cell(row=row, column=1, value=t.get("income_sources", "Income sources")).font = _f(bold=True, size=12)
    row += 1
    header_row(ws, row, _head(t, ctx, t.get("income_source", "Source"), comparing))
    groups = {g["source"]: g for g in d["groups"]}
    for s in d["sources"]:
        row += 1
        g = groups.get(s["id"], {"amount_a": 0, "amount_b": 0, "count_a": 0})
        c = put(ws, row, 1, income_source_label(t, s["id"]))
        c.fill = _fill(argb(SOURCE_COLORS[s["id"]]))
        c.font = _f(bold=True, size=10, color=text_on(SOURCE_COLORS[s["id"]]))
        _values(ws, row, comparing, sa["total"], g["amount_a"], g["amount_b"], g["count_a"])
    finish(ws, [34, 20, 20, 18, 12], 5)


def _breakdown(ws, ctx):
    t, d = ctx["t"], ctx["data"]
    comparing = d["grand"]["total_b"] is not None
    head = _head(t, ctx, t.get("income_item", "Item"), comparing)
    n, total, row = len(head), d["stats_a"]["total"], 5
    title_band(ws, ctx, n)
    header_row(ws, row, head)
    for g in d["groups"]:
        label = income_source_label(t, g["source"])
        row += 1
        put(ws, row, 1, label)
        style_row(ws, row, n, "group", SOURCE_COLORS[g["source"]])
        for it in g["items"]:
            row += 1
            put(ws, row, 1, income_item_label(t, g["source"], it["key"])).alignment = Alignment(indent=2)
            _values(ws, row, comparing, total, it["amount_a"], it["amount_b"], it["count_a"])
        row += 1
        put(ws, row, 1, f"{t.get('income_subtotal', 'Subtotal')} — {label}", bold=True)
        _values(ws, row, comparing, total, g["amount_a"], g["amount_b"], g["count_a"], bold=True)
        style_row(ws, row, n, "sub")
    row += 1
    put(ws, row, 1, t.get("income_grand", "Total income"))
    _values(ws, row, comparing, total, d["grand"]["total_a"], d["grand"]["total_b"] or 0, d["stats_a"]["records"], bold=True)
    style_row(ws, row, n, "grand")
    finish(ws, [38, 20, 20, 18, 12], 6)


def _records(ws, ctx):
    t, d = ctx["t"], ctx["data"]
    head = [t.get("income_source", "Source"), t.get("income_period", "Period"), t.get("income_date", "Date"),
            t.get("income_ref", "Reference"), t.get("income_amount", "Amount")]
    keys = {p["key"]: i for i, p in enumerate(d["periods"])}
    title_band(ws, ctx, len(head))
    header_row(ws, 5, head)
    for r, rec in enumerate(sorted(d["records"], key=lambda x: (x["period"], x["date"], x["source"])), start=6):
        put(ws, r, 1, income_source_label(t, rec["source"])).font = _f(size=10, bold=True, color=argb(SOURCE_COLORS[rec["source"]]))
        put(ws, r, 2, ctx["labels"][keys.get(rec["period"], 0)])
        put(ws, r, 3, rec["date"])
        put(ws, r, 4, rec["ref"])
        put(ws, r, 5, rec["amount"], "money")
    finish(ws, [26, 22, 14, 26, 20], 6)


def income_excel_response(user, query):
    ctx = income_export_context(user, query)
    t = ctx["t"]
    wb = Workbook()
    sheets = [(wb.active, t.get("income_sheet_summary", "Summary"), _summary)]
    if ctx["data"]["mode"] == "multi":
        sheets.append((wb.create_sheet(), t.get("income_sheet_years", "Years"), years_sheet))
    sheets += [
        (wb.create_sheet(), t.get("income_sheet_breakdown", "Breakdown"), _breakdown),
        (wb.create_sheet(), t.get("income_sheet_records", "Records"), _records),
    ]
    for ws, title, build in sheets:
        ws.title = title[:31]
        build(ws, ctx)
        ws.sheet_view.rightToLeft = ctx["rtl"]
    localize_workbook(wb, ctx["lang"])
    buf = BytesIO()
    wb.save(buf)
    resp = HttpResponse(buf.getvalue(), content_type="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet")
    resp["Content-Disposition"] = 'attachment; filename="%s"' % income_filename(ctx["data"], ctx["lang"], "xlsx")
    return resp
