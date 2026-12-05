# Task 20261113-063639-explain-how-find-periods-in-ai
Goal: Explain how find_periods in ai/services/period_parser.py extracts month and year from a question.
Status: ANSWERED

## Answer (no file changes were made)
find_periods in ai/services/period_parser.py lowercases the input and scans it with four regexes, appending a (year, month) tuple for each mention: (1) _NAME_RE matches a month name (full or abbreviated, e.g. 'Sept', 'January') optionally followed by separators (space, -, /, , . ') and a 4-digit year — it validates the year is 1990–2100 and derives the month number by taking the first 3 letters of the matched name and looking them up in the _MONTHS list (index + 1). (2) _YM_RE matches 'YYYY-MM' (year first, month 01–12) and returns it as-is. (3) _MY_RE matches 'MM/YYYY' and swaps the groups so the year is first. (4) _REL_RE matches 'this/current/last/previous month'; it resolves to today's year/month (using timezone.localdate() if today isn't passed in), and for 'last'/'previous' steps back one month (to December of the previous year when in January). Results are one entry per mention, in no particular order.

## Work done

## Files changed (exact state)
- none

## Verification
Not applicable: no files were changed.

## Not run / open issues
- Browser E2E, real model quality and anything not listed above as PASSED were not verified by this run.

Tokens (as reported by the provider): in 5578, out 317
