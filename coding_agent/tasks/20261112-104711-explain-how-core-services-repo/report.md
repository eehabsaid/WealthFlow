# Task 20261112-104711-explain-how-core-services-repo
Goal: Explain how core/services/reports builds the Excel workbook's sheet order and what determines which sheets appear.
Status: ANSWERED

## Answer (no file changes were made)
Note: core/services/reports only contains ReportService (period income summary); the Excel workbook is actually built in core/reports/excel_main_generator.py (generate_excel). Sheet order is fixed and hard-coded by the sequence of wb.create_sheet() calls after removing the default sheet: 1) 'Exchange Rates' (latest_exchange_rates() + the user's BalanceEntry rows), 2) 'Gold Price' (GoldPrice rows), 3) one sheet per Company, ordered by Company.order, named after company.name, built from that company's salary_entries, 4) 'Bank-Certificates' (owner's BankCertificate rows), 5) 'BALANCE' (owner's BalanceEntry rows plus the per-company salary sheet rows collected in company_sheet_rows), 6) 'Currency Exchanges' (owner's CurrencyExchange rows), 7) 'Expenses' (owner's Expense rows). So the fixed sheets always appear; the only variable set of sheets is the per-company salary sheets, whose presence and order are determined by which Company objects the user has (ordered by their 'order' field). Sheets are not conditional on data being present — even an empty company still gets a sheet.

## Work done

## Files changed (exact state)
- none

## Verification
Not applicable: no files were changed.

## Not run / open issues
- Browser E2E, real model quality and anything not listed above as PASSED were not verified by this run.

Tokens (as reported by the provider): in 19590, out 523
