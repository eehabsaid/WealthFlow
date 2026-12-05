# Task 20261105-110437-add-a-small-reusable-utility-t
Goal: Add a small reusable utility to the existing frontend that formats monetary amounts consistently using the application's existing currency and locale settings. First inspect the existing implementation and reuse its conventions. Do not duplicate existing functionality. List every file that needs to change, explain the changes, and identify the tests. Do not modify protected financial calculations.
Status: COMPLETED

## Work done
- P1 Inspect existing formatting + 2 more: done - Added a reusable fmtCurrency(n, code?) helper to static/js/app/formatting.js that formats a monetary amount using getNumberLocale() and the user's currency (baseCurrencyCode() from base_currency.js, which loads before formatting.js). It uses Intl currency styling with a fallback to fmt(n) + code. Exported it as window.fmtCurrency in static/js/app/index.js. Bumped the ?v= cachebust for formatting.j

## Files changed (exact state)
- static/js/app/formatting.js: written
- static/js/app/index.js: written
- templates/partials/scripts/02_reports_app_shell.html: written

## Verification
Overall: NOT VERIFIED (some checks did not run)
- django check: PASSED
- makemigrations --check: SKIPPED - no matching files changed
- pyflakes: SKIPPED - no matching files changed
- django tests: SKIPPED - no matching files changed
- eslint: NOT RUN - could not start: [WinError 193] %1 is not a valid Win32 application
- stylelint: SKIPPED - no matching files changed
- htmlhint: NOT RUN - could not start: [WinError 193] %1 is not a valid Win32 application
- prettier: NOT RUN - could not start: [WinError 193] %1 is not a valid Win32 application
- line limit (200): PASSED
- browser E2E: NOT RUN - UI files changed: you must run it locally (python scripts/run_full_e2e.py); M3 adds the runner

## Not run / open issues
- NOT RUN: eslint - could not start: [WinError 193] %1 is not a valid Win32 application
- NOT RUN: htmlhint - could not start: [WinError 193] %1 is not a valid Win32 application
- NOT RUN: prettier - could not start: [WinError 193] %1 is not a valid Win32 application
- NOT RUN: browser E2E - UI files changed: you must run it locally (python scripts/run_full_e2e.py); M3 adds the runner
- Browser E2E, real model quality and anything not listed above as PASSED were not verified by this run.

Tokens (as reported by the provider): in 124944, out 2739

## Agent's own summary (unverified claims)
- Added a reusable fmtCurrency(n, code?) helper to static/js/app/formatting.js that formats a monetary amount using getNumberLocale() and the user's currency (baseCurrencyCode() from base_currency.js, which loads before formatting.js). It uses Intl currency styling with a fallback to fmt(n) + code. Exported it as window.fmtCurrency in static/js/app/index.js. Bumped the ?v= cachebust for formatting.js in templates/partials/scripts/02_reports_app_shell.html. No protected financial calculation files 
