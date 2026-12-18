"""Cell-level style helpers for the Excel brand pass."""

from copy import copy

from openpyxl.styles import Alignment, Border, Font, PatternFill, Side
from openpyxl.utils import get_column_letter

from core.reports.theme_palette import argb

from .constants import FONT, MAX_COL_WIDTH, MIN_COL_WIDTH, WHITE, fill_map


def fill(rgb):
    return PatternFill("solid", fgColor=rgb)


def style_header(ws, row, first_col, last_col, size=11):
    """One header style for every table: navy fill, accent underline, white bold Arial."""
    side = Side(style="medium", color=argb("accent"))
    for c in range(first_col, last_col + 1):
        cell = ws.cell(row=row, column=c)
        cell.fill = fill(argb("brand"))
        cell.font = Font(name=FONT, bold=True, size=size, color=WHITE)
        cell.alignment = Alignment(horizontal="center", vertical="center", wrap_text=True)
        cell.border = Border(bottom=side, left=Side(style="thin", color=argb("brand-line")))
    ws.row_dimensions[row].height = 24


def style_total_row(ws, row, first_col, last_col):
    top = Side(style="thin", color=argb("accent"))
    for c in range(first_col, last_col + 1):
        cell = ws.cell(row=row, column=c)
        cell.fill = fill(argb("total-bg"))
        cell.font = Font(name=FONT, bold=True, size=11, color=argb("ink"))
        cell.border = Border(top=top, bottom=top)


def unify_font_and_fills(ws):
    """Replace legacy black / 1F497D / 203864 fills and mixed fonts with the brand set."""
    legacy = fill_map()
    for row in ws.iter_rows():
        for cell in row:
            fg = cell.fill.fgColor.rgb if cell.fill.fill_type == "solid" else None
            on_dark = False
            if isinstance(fg, str) and fg in legacy:
                cell.fill = fill(legacy[fg])
                on_dark = True
            f = copy(cell.font)
            color = WHITE if on_dark else (f.color.rgb if f.color and isinstance(f.color.rgb, str) else None)
            cell.font = Font(
                name=FONT, size=f.size or 11, bold=f.bold,
                italic=False if on_dark else f.italic, color=color,
            )


def fit_columns(ws, skip_merged_rows=()):
    """Sensible widths: content length + padding, clamped, dates/numbers compact."""
    widths = {}
    for row in ws.iter_rows():
        for cell in row:
            if cell.value is None or cell.row in skip_merged_rows:
                continue
            v = cell.value
            if isinstance(v, str) and v.startswith("="):
                n = 16
            elif hasattr(v, "year"):
                n = 13
            elif isinstance(v, (int, float)):
                n = len(f"{v:,.2f}") + 4
            else:
                n = len(str(v)) + 3
            idx = cell.column
            widths[idx] = max(widths.get(idx, 0), n)
    for idx, w in widths.items():
        letter = get_column_letter(idx)
        cur = ws.column_dimensions[letter].width or 0
        ws.column_dimensions[letter].width = max(MIN_COL_WIDTH, min(MAX_COL_WIDTH, max(w, cur if cur < MAX_COL_WIDTH else 0)))


def zebra(ws, first_row, last_row, first_col, last_col, rgb):
    for r in range(first_row, last_row + 1):
        if (r - first_row) % 2 == 1:
            for c in range(first_col, last_col + 1):
                cell = ws.cell(row=r, column=c)
                if cell.fill.fill_type != "solid":
                    cell.fill = fill(rgb)
