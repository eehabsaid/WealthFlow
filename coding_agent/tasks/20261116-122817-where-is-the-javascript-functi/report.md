# Task 20261116-122817-where-is-the-javascript-functi
Goal: Where is the JavaScript function `_ruleSummary` (defined in `static/js/reminders/rules.js`) used? List the files, scripts and templates, and say what each one does with it. Answer only; do not plan or change anything.
Status: ANSWERED

## Answer (no file changes were made)
The function `_ruleSummary` is defined in static/js/reminders/rules.js (line 3) and used in exactly one place: static/js/reminders/index.js, line 46, where it is called as `${_ruleSummary(r)}` while rendering each reminder-rule row in the rules list table — it fills the 'trigger' cell with a short human-readable summary (e.g. 'N days before expiry' for cert_maturity rules, or 'trigger: day' for salary rules). Both scripts are loaded from the template templates/partials/scripts/09_other_modules.html (lines 32 and 34, rules.js then index.js). No other files, scripts or templates reference `_ruleSummary`.

## Work done

## Files changed (exact state)
- none

## Verification
Not applicable: no files were changed.

## Not run / open issues
- Browser E2E, real model quality and anything not listed above as PASSED were not verified by this run.

Tokens (as reported by the provider): in 14849, out 401
