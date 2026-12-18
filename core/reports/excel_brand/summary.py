"""Summary sheet (first tab): key figures + one row per employer. All values are live formulas."""

from datetime import date

from openpyxl.styles import Alignment, Font

from core.reports.theme_palette import argb

from .constants import FMT_NUM, FONT, WHITE, tab_colors
from .styles import fill, style_header, style_total_row, zebra


def _q(name):
    return "'" + str(name).replace("'", "''") + "'"


def _grand_total_row(ws):
    for r in range(ws.max_row, 0, -1):
        if ws.cell(row=r, column=1).value == "Total":
            return r
    return None


def _title(ws, text, sub):
    ws.merge_cells("A1:G1")
    c = ws["A1"]
    c.value = text
    c.font = Font(name=FONT, bold=True, size=16, color=WHITE)
    c.fill = fill(argb("brand"))
    c.alignment = Alignment(horizontal="left", vertical="center", indent=1)
    ws.row_dimensions[1].height = 32
    ws["A2"] = sub
    ws["A2"].font = Font(name=FONT, italic=True, size=10, color="FF4A6399")


def build_summary_sheet(wb, company_names, base_code):
    ws = wb.create_sheet("Summary")
    ws.sheet_properties.tabColor = tab_colors()["summary"]
    _title(ws, "WealthFlow - Financial Summary", f"Generated {date.today():%d-%b-%Y} | base currency {base_code}")
    bal = wb["BALANCE"] if "BALANCE" in wb.sheetnames else None

    ws["A4"], ws["B4"] = "Key figure", "Value"
    style_header(ws, 4, 1, 2)
    kpis = [
        ("Total balance (base currency)", "=BALANCE!B7", 7),
        (f"{base_code} balance", "=BALANCE!B6", 6),
        ("Certificates balance", "=BALANCE!B5", 5),
        ("Total pays (all employers)", "=BALANCE!B11", 11),
        ("Total work months", "=BALANCE!B12", 12),
    ]
    row = 5
    for label, formula, src in kpis:
        ws.cell(row=row, column=1, value=label)
        c = ws.cell(row=row, column=2, value=formula)
        c.number_format = bal.cell(row=src, column=2).number_format if bal else FMT_NUM
        c.font = Font(name=FONT, bold=True, size=11)
        row += 1
    zebra(ws, 5, row - 1, 1, 2, argb("zebra"))

    row += 1
    hdr = row
    for i, h in enumerate(("Employer", "Work months", "Net", "Gross", "Paid", "Remaining", "Bonus"), 1):
        ws.cell(row=hdr, column=i, value=h)
    style_header(ws, hdr, 1, 7)
    row += 1
    first = row
    for name in company_names:
        src = wb[name]
        t = _grand_total_row(src)
        ws.cell(row=row, column=1, value=name)
        for i, col in enumerate("BCDEFG", 2):
            c = ws.cell(row=row, column=i, value=f"={_q(name)}!{col}{t}" if t else 0)
            c.number_format = "0" if col == "B" else src.cell(row=t or 4, column=i).number_format or FMT_NUM
        row += 1
    if company_names:
        ws.cell(row=row, column=1, value="Total")
        for i, col in enumerate("BCDEFG", 2):
            c = ws.cell(row=row, column=i, value=f"=SUM({col}{first}:{col}{row - 1})")
            c.number_format = "0" if col == "B" else ws.cell(row=first, column=i).number_format
        zebra(ws, first, row - 1, 1, 7, argb("zebra"))
        style_total_row(ws, row, 1, 7)
        ws.auto_filter.ref = f"A{hdr}:G{row - 1}"
    ws.freeze_panes = "A3"
    ws.column_dimensions["A"].width = 34
    for col in "BCDEFG":
        ws.column_dimensions[col].width = 20
    wb.move_sheet(ws, offset=-(len(wb.sheetnames) - 1))
    wb.active = 0
    return ws
