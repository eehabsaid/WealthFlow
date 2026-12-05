# Task 20261116-100141-describe-the-inputs-and-the-re
Goal: Describe the inputs and the return value of `build_monthly_summary` in `core/ai_pack/providers/expenses_provider/aggregation.py`, and any case where it returns early or raises. Answer only; do not plan or change anything.
Status: ANSWERED

## Answer (no file changes were made)
build_monthly_summary(by_month, format_currency) in core/ai_pack/providers/expenses_provider/aggregation.py (lines 25-38).

Inputs: by_month — a dict keyed by (year, month) tuples whose values are dicts containing at least "total" (numeric) and "count" (numeric); format_currency — a callable that formats the rounded total into a display string.

Return value: a list of dicts, one per (year, month), sorted by (year, month) descending (most recent first). Each dict has "year" (int), "month" (int), "total_spending" (bucket total rounded to 2 decimals), "total_spending_formatted" (that value through format_currency), and "transactions_count" (bucket count as int). Total only, no category split.

Early return / raises: there is no early return — an empty by_month yields an empty list. It raises no explicit exceptions, but will implicitly raise KeyError if a bucket dict lacks "total" or "count", TypeError if the values are non-numeric or a key isn't a 2-tuple, and propagates any exception raised by format_currency.

## Work done

## Files changed (exact state)
- none

## Verification
Not applicable: no files were changed.

## Not run / open issues
- Browser E2E, real model quality and anything not listed above as PASSED were not verified by this run.

Tokens (as reported by the provider): in 13877, out 772
