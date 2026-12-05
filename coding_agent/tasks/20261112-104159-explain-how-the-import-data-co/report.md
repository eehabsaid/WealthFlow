# Task 20261112-104159-explain-how-the-import-data-co
Goal: Explain how the import_data column mapper decides a row is a duplicate of an existing expense.
Status: ANSWERED

## Answer (no file changes were made)
Duplicate detection isn't actually done in the column mapper — the column mapper (`core/services/import_data/column_mapper.py`) only heuristically pre-fills which uploaded column is date/amount/description/category (keyword match against English/Arabic bank-export headers) and provides `parse_date_value`/`parse_amount_value` helpers. The real duplicate decision lives in `core/services/import_data/duplicate_detector.py`, `find_duplicates(owner, parsed_rows)`:

1. It collects the set of distinct dates present in the parsed rows (rows without a date are skipped) and returns an empty set if there are none.
2. It loads existing `Expense` rows for the same owner whose date is in that set, pulling only `date`, `amount`, and `description`.
3. For each parsed row it compares against the existing rows and flags the row as a duplicate when ALL of the following hold:
   - Same `date` (exact date equality),
   - Same amount: the row's amount (converted to `Decimal`) differs from the existing expense's `amount` by no more than `AMOUNT_TOLERANCE = Decimal("0.01")`. The docstring notes this compares the currency-neutral `amount` (not `amount_base`) because the imported row hasn't been currency-converted yet,
   - Same description: both descriptions, stripped and lowercased, are exactly equal.
4. It returns a set of indices into `parsed_rows` that match; the confirm step (`ImportService`) uses that set to skip those rows instead of creating new expenses.

So the rule is: same owner + same date + amount within 1 cent + identical normalized description = duplicate.

## Work done

## Files changed (exact state)
- none

## Verification
Not applicable: no files were changed.

## Not run / open issues
- Browser E2E, real model quality and anything not listed above as PASSED were not verified by this run.

Tokens (as reported by the provider): in 13500, out 550
