"""Grand-total row builder for the salary sheet builder.

Pure code motion from the original excel_salary_builder.py (the tail of
build_salary_sheet, after the per-year loop) — same logic, same order of
operations, only relocated for file-size compliance.
"""

from openpyxl.styles import Font

from core.reports.excel_formatting_helpers import fmt_base, _thin, _fill

LABEL_MAP = {
    "NTG": "Total",
    "Giza Systems": "Total",
    "Giza Systems (2)": "Total",
    "Giza Systems (3)": "Total",
    "ElSeweedy Technology": "Total",
    "Dedalus": "Total",
    "Globemed": "Total",
}


def build_grand_total(ws, row, total_rows, name, cols, has_bonus):
    """Write the final grand-total row summing every per-year total row."""
    fill_black = _fill("FF000000")
    sr = row
    label = LABEL_MAP.get(name, "Total")

    for c in range(1, cols + 1):
        sc = ws.cell(row=sr, column=c)
        sc.fill = fill_black
        sc.font = Font(bold=True, size=11, name="Arial", color="FFFFFFFF")
        sc.border = _thin()

    ws.cell(row=sr, column=1, value=label)
    b_ref = "+".join(f"B{r}" for r in total_rows)
    ws.cell(row=sr, column=2, value=f"={b_ref}")
    ws.cell(row=sr, column=2).number_format = "0" if name != "NTG" else "General"
    c_ref = "+".join(f"C{r}" for r in total_rows)
    d_ref = "+".join(f"D{r}" for r in total_rows)
    e_ref = "+".join(f"E{r}" for r in total_rows)
    ws.cell(row=sr, column=3, value=f"={c_ref}")
    ws.cell(row=sr, column=3).number_format = fmt_base()
    ws.cell(row=sr, column=4, value=f"={d_ref}")
    ws.cell(row=sr, column=4).number_format = fmt_base()
    ws.cell(row=sr, column=5, value=f"={e_ref}")
    ws.cell(row=sr, column=5).number_format = fmt_base()
    ws.cell(row=sr, column=6, value=f"=E{sr}-C{sr}")
    ws.cell(row=sr, column=6).number_format = fmt_base()

    if has_bonus:
        g_ref = "+".join(f"G{r}" for r in total_rows)
        ws.cell(row=sr, column=7, value=f"={g_ref}")
        ws.cell(row=sr, column=7).number_format = fmt_base()

    ws.row_dimensions[sr].height = 21.0 if name == "NTG" else None

    return sr
