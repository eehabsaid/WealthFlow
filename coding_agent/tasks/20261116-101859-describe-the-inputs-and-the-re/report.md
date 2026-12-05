# Task 20261116-101859-describe-the-inputs-and-the-re
Goal: Describe the inputs and the return value of `build_monthly_summary` in `core/ai_pack/providers/expenses_provider/aggregation.py`, and any case where it returns early or raises. Answer only; do not plan or change anything.
Status: ANSWERED

## Answer (no file changes were made)
build_monthly_summary(by_month, format_currency) in core/ai_pack/providers/expenses_provider/aggregation.py takes two inputs: by_month — a dict mapping (year, month) tuples to dicts that each contain a 'total' (number) and a 'count' — and format_currency — a callable used to format amounts. It returns a list of dicts, one per (year, month) key, sorted in reverse chronological order (newest month first). Each dict has: 'year' (int), 'month' (int), 'total_spending' (round(total, 2)), 'total_spending_formatted' (format_currency of that value), and 'transactions_count' (int(count)). It never returns early: it always returns the summary list (an empty list if by_month is empty). It never raises a custom error, but it can raise a KeyError if a bucket lacks 'total' or 'count', a TypeError if the keys aren't 2-tuples or values aren't numeric, or whatever error format_currency raises. It is a pure function with no I/O.

## Work done

## Files changed (exact state)
- none

## Verification
Not applicable: no files were changed.

## Not run / open issues
- Browser E2E, real model quality and anything not listed above as PASSED were not verified by this run.

Tokens (as reported by the provider): in 5847, out 277
