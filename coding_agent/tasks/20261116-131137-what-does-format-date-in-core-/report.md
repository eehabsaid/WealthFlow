# Task 20261116-131137-what-does-format-date-in-core-
Goal: What does `format_date` in `core/utils/date_formatter.py` do? Explain it from the code. Answer only; do not plan or change anything.
Status: ANSWERED

## Answer (no file changes were made)
format_date(value, lang=None) in core/utils/date_formatter.py formats a date into a localized 'dd-mmm-yyyy' string. Behavior: returns "" for None or empty strings, and passes "-" through unchanged. It resolves the language (defaulting to AppSettings' active_language, else "en") and loads translations from static/i18n/{lang}.json via get_i18n_dict (cached in _TRANSLATION_CACHE). It handles datetime objects (extracting the date plus an optional " HH:MM" or " HH:MM:SS" time part), date objects, and strings matching ISO (YYYY-MM-DD[ T/HH:MM[:SS]]) or day-first (DD-MM-YYYY / DD/MM/YYYY with optional time) patterns via regex. It builds the result as zero-padded day, the month name from the translation key month_short_{1..12} (falling back to strftime %b), the year, and the preserved time part, e.g. "27-Jul-2026" or "05-Jan-2026". Any parsing failure is caught and the original string is returned, so it never raises.

## Work done

## Files changed (exact state)
- none

## Verification
Not applicable: no files were changed.

## Not run / open issues
- Browser E2E, real model quality and anything not listed above as PASSED were not verified by this run.

Tokens (as reported by the provider): in 10244, out 342
