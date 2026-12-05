# Task 20261112-091034-explain-how-import-data-maps-a
Goal: Explain how import_data maps an uploaded file's rows onto existing models.
Status: ANSWERED

## Answer (no file changes were made)
import_data is a two-step, stateless flow built around `ImportService` (core/services/import_data/import_service.py):

1. **Preview** (`ImportService.preview`): `parse_uploaded_file` (parsers.py) reads the CSV/Excel into a header list + list-of-dicts rows. `suggest_mapping` (column_mapper.py) heuristically matches headers to four logical fields — date, amount, description, category — using English/Arabic keyword lists (e.g. "date", "مبلغ", "تاريخ"). The response returns the headers, the suggested mapping, a 20-row sample, and ALL rows. The browser keeps the rows; there is no server-side temp file or session state.

2. **Confirm** (`ImportService.confirm(owner, rows, mapping, currency_id, category_id, payment_method, skip_duplicates)`): The user-edited mapping plus the same rows come back from the client. `_normalize_rows` applies the mapping to each raw row, parsing the date (`parse_date_value`, tries several formats) and amount (`parse_amount_value`, strips commas, handles `( )` negatives), and flags rows with `invalid_or_missing_date` or `invalid_or_missing_amount`.

3. **Duplicate detection**: `find_duplicates` (duplicate_detector.py) compares normalized rows against the owner's existing `Expense` rows; matching indices are skipped when `skip_duplicates` is on.

4. **Creation**: Each clean, non-duplicate row is created via `ExpenseService.create_expense` (never a direct model write), passing date, the single user-chosen `category_id`, description (falling back to category_name or "Imported transaction"), amount, `currency_id`, and `payment_method`, with notes "Imported from file". `ExpenseService` handles ownership checks, currency-to-base conversion (`CurrencyConversionService.strict_rate`) and balance adjustment in one transaction. Any `ValueError` (e.g. `matching_balance_entry_not_found`, `insufficient_balance`) is caught per row and recorded as an error without aborting the rest.

The result reports `created_count`, the created expenses, `skipped_duplicate_count`, and a per-row `errors` list (row index + reason). So the mapping is: raw file row → (user-confirmed column mapping) → normalized {date, amount, description, category_name} → deduplicated → one `Expense` per row via `ExpenseService`.

## Work done

## Files changed (exact state)
- none

## Verification
Not applicable: no files were changed.

## Not run / open issues
- Browser E2E, real model quality and anything not listed above as PASSED were not verified by this run.

Tokens (as reported by the provider): in 14616, out 651
