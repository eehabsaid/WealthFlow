"""Theme styling for the Fixed Assets Excel report (colours from the user's theme export tokens)."""

import datetime

from openpyxl.styles import Alignment, Border, Font, PatternFill, Side
from openpyxl.utils import get_column_letter

from core.reports.excel_brand.constants import FMT_DATE, FMT_NUM, FMT_PCT, FONT
from core.reports.theme_palette import argb

_TAB_TOKENS = {
    "Summary": "brand",
    "Sale": "accent",
    "Acquisition Costs": "cat-1",
    "Renovations": "cat-2",
    "Furniture": "cat-3",
    "Valuations": "cat-4",
    "Photos": "cat-5",
}
_MONEY_COLS = {
    "Summary": (5, 6, 7, 8, 13),
    "Sale": (3, 4, 5),
    "Acquisition Costs": (4,),
    "Renovations": (4,),
    "Furniture": (4,),
    "Valuations": (3,),
    "Photos": (),
}
_DATE_COLS = {
    "Summary": (4, 12),
    "Sale": (2,),
    "Acquisition Costs": (2,),
    "Renovations": (2,),
    "Furniture": (3,),
    "Valuations": (2,),
    "Photos": (),
}


def _fill(token):
    return PatternFill("solid", fgColor=argb(token))


def _last_col(ws, row):
    last = 1
    for cell in ws[row]:
        if cell.value is not None:
            last = cell.column
    return last


def _last_row(ws):
    for row in range(ws.max_row, 0, -1):
        if any(cell.value is not None for cell in ws[row]):
            return row
    return 1


def _is_number(value):
    return isinstance(value, (int, float)) and not isinstance(value, bool)


def _style_header(ws, last_col):
    accent = Side(style="medium", color=argb("accent"))
    line = Side(style="thin", color=argb("brand-line"))
    for col in range(1, last_col + 1):
        cell = ws.cell(row=1, column=col)
        cell.fill = _fill("brand")
        cell.font = Font(name=FONT, bold=True, size=11, color=argb("on-brand"))
        cell.alignment = Alignment(horizontal="center", vertical="center", wrap_text=True)
        cell.border = Border(bottom=accent, left=line)
    ws.row_dimensions[1].height = 24


def _style_body(ws, first_row, last_row, last_col):
    font = Font(name=FONT, size=10, color=argb("ink"))
    border = Border(bottom=Side(style="thin", color=argb("grid")))
    money_cols = _MONEY_COLS.get(ws.title, ())
    date_cols = _DATE_COLS.get(ws.title, ())
    for row in range(first_row, last_row + 1):
        for col in range(1, last_col + 1):
            cell = ws.cell(row=row, column=col)
            cell.font = font
            cell.border = border
            cell.alignment = Alignment(vertical="center")
            if col in money_cols and _is_number(cell.value) and cell.number_format == "General":
                cell.number_format = FMT_NUM
            elif col in date_cols and isinstance(cell.value, (datetime.date, datetime.datetime)):
                cell.number_format = FMT_DATE
            if (row - first_row) % 2 == 1:
                cell.fill = _fill("zebra")


def _style_totals(ws, rows, last_col):
    edge = Side(style="thin", color=argb("accent"))
    for row in rows:
        for col in range(1, last_col + 1):
            cell = ws.cell(row=row, column=col)
            cell.fill = _fill("total-bg")
            cell.font = Font(name=FONT, bold=True, size=11, color=argb("ink"))
            cell.border = Border(top=edge, bottom=edge)
    for row in rows[:-1]:
        ws.cell(row=row, column=2).number_format = FMT_NUM
    ws.cell(row=rows[-1], column=2).number_format = FMT_PCT


def _style_sheet(ws, lang, scope, asset_count, index):
    last_col = _last_col(ws, 1)
    last_row = _last_row(ws)
    _style_header(ws, last_col)
    if ws.title == "Summary":
        data_end = 1 + asset_count
        total_rows = []
        if scope == "portfolio":
            total_rows = [
                row
                for row in (last_row - 2, last_row - 1, last_row)
                if row > data_end and ws.cell(row=row, column=1).value is not None
            ]
    else:
        data_end = last_row
        total_rows = []
    if data_end >= 2:
        _style_body(ws, 2, data_end, last_col)
    if total_rows:
        _style_totals(ws, total_rows, last_col)
    filter_end = data_end if ws.title == "Summary" else last_row
    ws.auto_filter.ref = f"A1:{get_column_letter(last_col)}{max(filter_end, 1)}"
    ws.freeze_panes = "A2"
    token = _TAB_TOKENS.get(ws.title, f"cat-{(index % 8) + 1}")
    ws.sheet_properties.tabColor = argb(token)[2:]
    ws.sheet_view.rightToLeft = lang == "ar"


def apply_fixed_asset_styling(wb, lang, scope, asset_count):
    for index, ws in enumerate(wb.worksheets):
        _style_sheet(ws, lang, scope, asset_count, index)
