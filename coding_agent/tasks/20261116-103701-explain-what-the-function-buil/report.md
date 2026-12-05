# Task 20261116-103701-explain-what-the-function-buil
Goal: Explain what the function `build_sale_sheet` in `core/reports/fixed_asset_excel_report_generator/sale_sheet.py` does and when it is called. Answer only; do not plan or change anything.
Status: ANSWERED

## Answer (no file changes were made)
build_sale_sheet(wb, lang, t, assets, header_font) creates the "Sale" worksheet of the fixed-asset Excel report. It adds a bold header row (Asset Name, Sale Date, Sale Price (base), Selling Expenses (base), Net Sale Amount, Deposit Balance, Notes — labels localized via fixed_asset_report_label), then iterates over the given assets, skips any without a sale record, and appends one row per sold asset with its name, sale date, sale price, selling expenses, net sale amount, deposit balance ID and notes (amounts coerced to float, defaults 0). It returns the worksheet object.

It is called once in core/reports/fixed_asset_excel_report_generator/generator.py (line 41), inside the GET handler of the fixed-asset Excel report API view, right after build_summary_sheet and before build_collection_sheets, after the workbook is created — i.e. whenever a user requests the fixed-asset Excel report download.

## Work done

## Files changed (exact state)
- none

## Verification
Not applicable: no files were changed.

## Not run / open issues
- Browser E2E, real model quality and anything not listed above as PASSED were not verified by this run.

Tokens (as reported by the provider): in 12208, out 374
