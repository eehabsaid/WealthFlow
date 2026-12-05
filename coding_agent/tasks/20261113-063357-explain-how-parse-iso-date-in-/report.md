# Task 20261113-063357-explain-how-parse-iso-date-in-
Goal: Explain how parse_iso_date in core/reports/report_utils.py handles bad input.
Status: ANSWERED

## Answer (no file changes were made)
parse_iso_date (core/reports/report_utils.py:49-57) handles bad input by returning None rather than raising. It first returns None for falsy values or the strings '' and 'None' (after strip). If the value is already a datetime.date (or subclass) it's returned as-is. Otherwise it tries datetime.date.fromisoformat(str(value).strip()); if that raises ValueError (unparseable/malformed date string) or TypeError (value that can't be coerced), the exception is caught and None is returned. So every bad input — None, empty/whitespace strings, 'None', malformed date strings, or non-string non-date objects that fail conversion — silently yields None, and callers must check for None to detect an invalid date.

## Work done

## Files changed (exact state)
- none

## Verification
Not applicable: no files were changed.

## Not run / open issues
- Browser E2E, real model quality and anything not listed above as PASSED were not verified by this run.

Tokens (as reported by the provider): in 5336, out 252
