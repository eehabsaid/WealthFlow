# Task 20261112-090822-explain-how-the-reports-servic
Goal: Explain how the reports service aggregates expenses and balances into a report.
Status: ANSWERED

## Answer (no file changes were made)
The reports service aggregates expenses and balances into a multi-sheet Excel workbook via core/reports/excel_main_generator.py:generate_excel(owner, output_path, lang).

1. Base currency: it calls set_report_base_code(get_user_base_code(owner)) so all formatting helpers know the user's base currency.

2. Data loading (one query each, owner-filtered): companies (ordered), balance_entries = BalanceEntry.objects.select_related('currency','bank').filter(owner=owner), plus GoldPrice/BankCertificate/CurrencyExchange fetched inside their sheet builders. Expenses are passed as Expense.objects.filter(owner=owner).

3. Sheet assembly — each sheet is a thin builder in core/reports/excel_sheets_builder/ or excel_salary_builder/:
   - Exchange Rates (build_exchange_rates_sheet, using shared latest_exchange_rates()),
   - Gold Price,
   - one sheet per Company (build_salary_sheet; row info collected into company_sheet_rows for cross-sheet references),
   - Bank-Certificates,
   - BALANCE: build_balance_sheet(ws, balance_entries, company_sheet_rows, owner) — a phase pipeline in core/reports/excel_sheets_builder/build_balance_sheet/ (context.py, setup.py, home_row.py, bank_rows.py, totals.py) threading a BalanceSheetContext: setup (widths/header/lookup maps) -> home row -> per-bank EGP rows -> totals (certificate, EGP, all-balances, company pay/work-month totals). This is where balances are aggregated.
   - Currency Exchanges,
   - Expenses: build_expenses_sheet.

4. Expense aggregation (core/reports/excel_sheets_builder/expenses.py): writes a 10-column header, loads expenses ordered by (year, month, date), then groups with itertools.groupby by year and by month. Each row writes exp.amount_base (the base-currency amount converted at save time by ExpenseService, so mixed-currency sums are correct; raw currency shown in a separate column) formatted with fmt_base_cert(). After each month it writes a '<Month> Total' row with =SUM(G..:G..); after each year a '<Year> Total' row with =SUMIF(B..:B.., year, G..:G..) recording its row number; finally a 'Grand Total' row summing the year-total cells (e.g. =G10+G25+G40). All totals are live Excel formulas, not precomputed numbers.

5. Output: saved to output_path or serialized into an io.BytesIO buffer returned to callers (excel_workbook_generator.py / report_generators.py) for the HTTP response.

Design notes: the report layer contains no business rules — it only reads persisted, already-converted Decimal values (amount_base, stored BalanceEntry amounts) and aggregates via Excel formulas; base-currency conversion happens at write time in ExpenseService/balance services. Sheets are small modules (<=200 lines per convention). Tests: core/tests/reports/test_currency_neutral_reports.py and core/tests/currency/test_latest_rates.py call generate_excel(user) directly.

## Work done

## Files changed (exact state)
- none

## Verification
Not applicable: no files were changed.

## Not run / open issues
- Browser E2E, real model quality and anything not listed above as PASSED were not verified by this run.

Tokens (as reported by the provider): in 37902, out 2324
