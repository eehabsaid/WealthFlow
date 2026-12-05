# Task 20261113-063345-explain-how-month-sort-key-in-
Goal: Explain how month_sort_key in core/reports/report_utils.py orders months in a report.
Status: ANSWERED

## Answer (no file changes were made)
month_sort_key in core/reports/report_utils.py (lines 22-26) converts a report entry dict into a numeric sort key based on its "month" field. It looks up the month name in the module-level MONTH_ORDER list, which is an ordered list of the English month names "January" through "December" (lines 7-20). MONTH_ORDER.index(month) returns the 0-based position of that name, so sorting a list of entries with key=month_sort_key orders them January (0), February (1), ... December (11) — i.e. calendar order rather than alphabetical order. If the entry has no "month" key, or its value is not one of the twelve English month names, .index() raises ValueError and the except clause returns len(MONTH_ORDER) (12), pushing that entry after all recognized months. Note this is distinct from the similar month_sort_key in core/utils/__init__.py (which returns 99 as the fallback) and core/ai_pack/providers/salary_provider/constants.py (which sorts SalaryEntry objects by a (year, month) tuple); the report one takes a plain dict and only handles the month name, not the year.

## Work done

## Files changed (exact state)
- none

## Verification
Not applicable: no files were changed.

## Not run / open issues
- Browser E2E, real model quality and anything not listed above as PASSED were not verified by this run.

Tokens (as reported by the provider): in 12703, out 403
