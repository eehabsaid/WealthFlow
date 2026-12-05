# Task 20261116-131249-which-parts-of-the-code-call-o
Goal: Which parts of the code call or import `resolve_period` from `core/reports/generate_report_generator/data_phase.py`? Say briefly what each caller needs it for. Answer only; do not plan or change anything.
Status: ANSWERED

## Answer (no file changes were made)
Only one caller: `build_report_data()` in the same file (`core/reports/generate_report_generator/data_phase.py:57`) calls `resolve_period(data, t, owner)` to determine the report period type (monthly/yearly/custom), the title, the PDF filename, and the filtered Expense queryset, which it then uses to compute income/expense/savings aggregates and category totals for the report. No other module imports or calls it — the package `__init__.py` only re-exports `GenerateReportGenerator` and merely mentions `resolve_period` in its docstring.

## Work done

## Files changed (exact state)
- none

## Verification
Not applicable: no files were changed.

## Not run / open issues
- Browser E2E, real model quality and anything not listed above as PASSED were not verified by this run.

Tokens (as reported by the provider): in 14684, out 367
