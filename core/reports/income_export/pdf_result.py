"""Income Analytics PDF: income / expenses / net per period (every selected year in Multi-Year mode)."""
from reportlab.lib.units import cm
from reportlab.platypus import Table, TableStyle

from core.reports.income_export.context import income_source_label
from core.reports.income_export.pdf_layout import WIDTH, money, txt


def result_table(lay, d, labels):
    multi = bool(d.get("series"))
    comparing = d["grand"]["total_b"] is not None
    cols = d["series"] if multi else [d["stats_a"]] + ([d["stats_b"]] if comparing else [])
    head = [lay.tr("income_source", "Source")] + [str(x) for x in labels[: len(cols)]]
    n = len(head)
    rows, style = [lay.row([txt(h) for h in head])], lay.base_style(n, 1)

    def add(label, values, bold=False):
        rows.append(lay.row([txt(label)] + [money(v) for v in values]))
        if bold:
            r = len(rows) - 1
            style.append(("FONTNAME", (0, r), (-1, r), lay.bold))

    if multi:
        for g in d["groups"]:
            add(income_source_label(lay.t, g["source"]), g["amounts"])
    add(lay.tr("income_grand", "Total income"), [c["total"] for c in cols], True)
    if not multi:
        add(lay.tr("income_src_expense", "Expenses"), [c["expense"] for c in cols])
    add(lay.tr("income_net_result", "Net result"), [c["net"] for c in cols], True)
    first = 5.2 * cm
    table = Table(rows, colWidths=lay.widths([first] + [(WIDTH - first) / (n - 1)] * (n - 1)), repeatRows=1)
    table.setStyle(TableStyle(style))
    return table
