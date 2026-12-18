"""Brand pass: one header style, filters, frozen headers, number formats, tab colours."""

from .constants import FMT_DATE, FMT_NUM, WHITE, tab_colors
from .styles import fit_columns, style_header, style_total_row, unify_font_and_fills

_REFERENCE = {"Exchange Rates", "Gold Price"}
_MONEY = {"Bank-Certificates", "BALANCE", "Currency Exchanges"}


def _last_col(ws, row):
    last = 1
    for c in ws[row]:
        if c.value is not None:
            last = c.column
    return last


def _last_data_row(ws, col=1):
    for r in range(ws.max_row, 0, -1):
        if ws.cell(row=r, column=col).value is not None:
            return r
    return 1


def _numfmt(ws, cols, first, last, fmt):
    for r in range(first, last + 1):
        for c in cols:
            cell = ws.cell(row=r, column=c)
            if isinstance(cell.value, (int, float)) and cell.number_format == "General":
                cell.number_format = fmt


def _brand_salary(ws):
    style_header(ws, 1, 1, 7)
    for r in (2, 3):
        ws.row_dimensions[r].height = 22
    ws["A2"].value = "Salary Details"
    ws.auto_filter.ref = f"A1:G{_last_data_row(ws)}"
    last = _last_data_row(ws)
    if ws.cell(row=last, column=1).value == "Total":
        style_total_row(ws, last, 1, 7)
        for c in range(1, 8):
            ws.cell(row=last, column=c).font = ws.cell(row=last, column=c).font.copy(color=WHITE)
            ws.cell(row=last, column=c).fill = ws.cell(row=1, column=1).fill.copy()
    ws.freeze_panes = "A4"
    ws.sheet_properties.tabColor = tab_colors()["employer"]
    fit_columns(ws, skip_merged_rows=(2, 3))


def _brand_simple(ws, ncols=None, filter_last=None, fmt_cols=(), tab="money", freeze="A2"):
    n = ncols or _last_col(ws, 1)
    style_header(ws, 1, 1, n)
    last = filter_last or _last_data_row(ws)
    ws.auto_filter.ref = f"A1:{ws.cell(row=1, column=n).column_letter}{max(last, 1)}"
    ws.freeze_panes = freeze
    _numfmt(ws, fmt_cols, 2, last, FMT_NUM)
    ws.sheet_properties.tabColor = tab_colors()[tab]


def apply_brand(wb, employer_names):
    for ws in wb.worksheets:
        unify_font_and_fills(ws)
        name = ws.title
        if name in employer_names:
            _brand_salary(ws)
        elif name == "Exchange Rates":
            _brand_simple(ws, 3, _last_data_row(ws), (2, 3), "reference")
            _numfmt(ws, (2, 3), 2, ws.max_row, "#,##0.00##")
        elif name == "Gold Price":
            _brand_simple(ws, 5, 9, (2, 3), "reference")
            style_header(ws, 10, 7, 9)
        elif name == "Bank-Certificates":
            _brand_simple(ws, 6, tab="money")
        elif name == "BALANCE":
            _brand_simple(ws, _last_col(ws, 1), tab="money")
            for r in (6, 7, 11, 12):
                style_total_row(ws, r, 1, 6)
        elif name == "Currency Exchanges":
            _brand_simple(ws, _last_col(ws, 1), tab="money")
        elif name == "Expenses":
            _brand_simple(ws, _last_col(ws, 1), fmt_cols=(7,), tab="expenses")
            for r in range(2, ws.max_row + 1):
                c = ws.cell(row=r, column=1)
                if hasattr(c.value, "year"):
                    c.number_format = FMT_DATE
        if name not in employer_names:
            fit_columns(ws)
