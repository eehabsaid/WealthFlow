"""Static layout constants for the salary Excel sheet builder.

Pure code motion from the original excel_salary_builder.py — same values,
only relocated for file-size compliance.
"""

# Column layout: A Year | B Month | C Net (expected) | D Gross | E Paid | F Remaining | G Bonus.
# BALANCE-sheet formulas read the Paid and Bonus totals through these letters, so change them here only.
PAID_COL = "E"
BONUS_COL = "G"

_WIDTHS = {"A": 13.7, "B": 16.1, "C": 16.0, "D": 16.0, "E": 19.3, "F": 15.6, "G": 14.3}
SALARY_COL_WIDTHS = {
    name: dict(_WIDTHS)
    for name in (
        "NTG", "Giza Systems", "Giza Systems (2)", "ElSeweedy Technology",
        "Dedalus", "Globemed", "Giza Systems (3)",
    )
}

YEAR_ROW_HT = 22.8

SALARY_FREEZE = {
    "NTG": "A4",
    "Giza Systems": "A4",
    "Giza Systems (2)": "A4",
    "ElSeweedy Technology": "A4",
    "Dedalus": "A4",
    "Globemed": "A4",
    "Giza Systems (3)": "A4",
}
