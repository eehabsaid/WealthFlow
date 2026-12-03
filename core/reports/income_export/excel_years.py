"""Income Analytics Excel: 'Years' sheet (Multi-Year mode) — every source per selected year, income / expenses / net."""
from core.reports.excel_formatting_helpers import _f, _fill
from core.reports.income_export.context import SOURCE_COLORS, income_source_label
from core.reports.income_export.excel_style import argb, finish, header_row, put, style_row, text_on, title_band


def years_sheet(ws, ctx):
    t, d = ctx["t"], ctx["data"]
    cols = d["series"]
    head = [t.get("income_source", "Source")] + [str(x) for x in ctx["labels"][: len(cols)]]
    title_band(ws, ctx, len(head))
    header_row(ws, 5, head)
    row = 5
    for g in d["groups"]:
        row += 1
        c = put(ws, row, 1, income_source_label(t, g["source"]))
        c.fill = _fill(argb(SOURCE_COLORS[g["source"]]))
        c.font = _f(bold=True, size=10, color=text_on(SOURCE_COLORS[g["source"]]))
        for i, v in enumerate(g["amounts"], start=2):
            put(ws, row, i, v, "money")
    for label, key in ((t.get("income_grand", "Total income"), "total"), (t.get("income_net_result", "Net result"), "net"),
                       (t.get("income_total_saving", "Total saving"), "saving")):
        row += 1
        put(ws, row, 1, label, bold=True)
        for i, c in enumerate(cols, start=2):
            put(ws, row, i, c[key], "money", bold=True)
        style_row(ws, row, len(head), "grand")
    finish(ws, [34] + [18] * min(len(cols), 10), 6)
