# Task 20261116-105024-which-parts-of-the-code-call-o
Goal: Which parts of the code call or import `has_arabic_text` from `ai/services/exports/pdf_fonts.py`? Say briefly what each caller needs it for. Answer only; do not plan or change anything.
Status: ANSWERED

## Answer (no file changes were made)
Two places reference it besides its definition in ai/services/exports/pdf_fonts.py: (1) internally in the same file (lines 124, 133, 137-138) inside process_pdf_text, where it decides whether a text segment (or a date's month name / surrounding prefix-suffix) contains Arabic and therefore must be reshaped/bidi-processed before PDF rendering; (2) core/reports/pdf_font_utils.py, which imports and re-exports it (it's in the module's __all__) so existing callers can keep importing from the legacy core.reports location — a compatibility shim, not a direct use. No other code calls or imports it.

## Work done

## Files changed (exact state)
- none

## Verification
Not applicable: no files were changed.

## Not run / open issues
- Browser E2E, real model quality and anything not listed above as PASSED were not verified by this run.

Tokens (as reported by the provider): in 8046, out 315
