"""Income Analytics Excel styling: title band, header row, typed cells (money / percent / count), row kinds."""
import datetime
from contextvars import ContextVar

from openpyxl.styles import Alignment, Border, Side

from core.reports.excel_formatting_helpers import _f, _fill, fmt_base

# When the export language is Arabic, numeric cells get an Arabic-Egypt locale
# tag so Excel displays Arabic-Indic digits (١٢٣) while the stored value stays a real number.
_AR = ContextVar("wf_income_excel_ar", default=False)
_AR_PREFIX = "[$-2000401]"


def set_arabic(flag: bool) -> None:
    _AR.set(bool(flag))


def _ar(fmt: str) -> str:
    return _AR_PREFIX + fmt if _AR.get() else fmt

NAVY = "FF0D1530"
ACCENT = "FF1A6EF5"
SUB_BG = "FFF3F6FC"
UP = "FF00A870"
DOWN = "FFE0284A"
LINE = Side(style="thin", color="FFD7E0EF")


def argb(hex_color):
    return "FF" + str(hex_color).lstrip("#").upper()


def text_on(hex_color):
    """White text on dark fills, navy text on light fills (e.g. the yellow certificate colour)."""
    c = str(hex_color).lstrip("#")
    r, g, b = (int(c[i:i + 2], 16) for i in (0, 2, 4))
    return NAVY if (0.299 * r + 0.587 * g + 0.114 * b) > 170 else "FFFFFFFF"


def tint(hex_color, keep=0.18):
    c = str(hex_color).lstrip("#")
    rgb = [int(c[i:i + 2], 16) for i in (0, 2, 4)]
    return "FF" + "".join(f"{round(255 - (255 - v) * keep):02X}" for v in rgb)


def title_band(ws, ctx, n_cols):
    """Rows 1-3: brand title band (merged), period / basis / currency, generated date."""
    t, d = ctx["t"], ctx["data"]
    basis = t.get("income_gross", "Gross") if d["basis"] == "gross" else t.get("income_net", "Net (paid)")
    lines = [
        (f"WealthFlow — {t.get('income_title', 'Income Analytics')}", _f(bold=True, size=15, color="FFFFFFFF"), 30),
        (f"{t.get('income_period', 'Period')}: {' vs '.join(ctx['labels'])}   ·   "
         f"{t.get('income_basis', 'Salary basis')}: {basis}   ·   {ctx['base_code']}", _f(size=10, color="FFC9D8F5"), 18),
        (f"{t.get('income_generated', 'Generated')}: {datetime.date.today().isoformat()}", _f(size=9, color="FF8FB4FF"), 16),
    ]
    for r, (text, font, height) in enumerate(lines, start=1):
        ws.merge_cells(start_row=r, start_column=1, end_row=r, end_column=n_cols)
        c = ws.cell(row=r, column=1, value=text)
        c.font, c.alignment = font, Alignment(horizontal="right" if ctx["rtl"] else "left", vertical="center", indent=1)
        for col in range(1, n_cols + 1):
            ws.cell(row=r, column=col).fill = _fill(NAVY)
        ws.row_dimensions[r].height = height
    for col in range(1, n_cols + 1):
        ws.cell(row=3, column=col).border = Border(bottom=Side(style="thick", color=ACCENT))


def header_row(ws, row, labels):
    for i, text in enumerate(labels, start=1):
        c = ws.cell(row=row, column=i, value=text)
        c.font, c.fill = _f(bold=True, color="FFFFFFFF", size=10), _fill(NAVY)
        c.alignment = Alignment(horizontal="center", vertical="center", wrap_text=True)
    ws.row_dimensions[row].height = 22


def put(ws, row, col, value, kind="text", bold=False, color=None):
    """kind: text | money | pct (value is a fraction) | count."""
    c = ws.cell(row=row, column=col, value=value)
    c.font = _f(bold=bold, size=10, color=color)
    c.border = Border(bottom=LINE)
    if kind == "money":
        c.number_format = _ar(fmt_base())
    elif kind == "pct":
        c.number_format = _ar("0.0%")
    elif kind == "count":
        c.number_format = _ar("0")
    if kind != "text":
        c.alignment = Alignment(horizontal="right")
    return c


def delta_color(a, b):
    return None if a == b else (UP if b > a else DOWN)


def style_row(ws, row, n_cols, kind, color=None):
    """kind: group (source tint + marker) | sub (light grey) | grand (navy, white, bold)."""
    for col in range(1, n_cols + 1):
        c = ws.cell(row=row, column=col)
        if kind == "group":
            c.fill, c.font = _fill(tint(color)), _f(bold=True, size=10)
        elif kind == "sub":
            c.fill = _fill(SUB_BG)
        elif kind == "grand":
            c.fill, c.font = _fill(NAVY), _f(bold=True, size=11, color="FFFFFFFF")
            c.border = Border(top=Side(style="medium", color=ACCENT))
    if kind == "group":
        ws.cell(row=row, column=1).border = Border(left=Side(style="thick", color=argb(color)), bottom=LINE)


def finish(ws, widths, freeze_row):
    for i, w in enumerate(widths, start=1):
        ws.column_dimensions[chr(64 + i)].width = w
    ws.freeze_panes = f"A{freeze_row}"
    ws.sheet_view.showGridLines = False
    ws.sheet_properties.pageSetUpPr.fitToPage = True
    ws.page_setup.fitToWidth, ws.page_setup.fitToHeight = 1, 0
    ws.page_setup.paperSize = ws.PAPERSIZE_A4
