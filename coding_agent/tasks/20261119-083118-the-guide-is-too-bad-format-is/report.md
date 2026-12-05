# Task 20261119-083118-the-guide-is-too-bad-format-is
Goal: the guide is too bad format is not complete !!!!
you don't have to respect 200 lines limit for the guide please check it and write it carefully
Status: COMPLETED

## Work done
- P1 Inspect remaining content inventory sections to translate (read page_descriptions.json in chunks): done - S1 done: inspected the full content inventory in ai/doc_engine/content/page_descriptions.json (1235 lines, ~95 sections: ai, settings tabs, auth, dashboard, financial-advisor, employment/salary, all-companies, balance, bank-certificates, fixed-assets + sub-tabs, exchange-rates, gold-price, expenses, expense-categories, reports, advanced-reports, budgets, import-data, billing-plans, dev-agent). Con
- P2 Rewrite docs/user_guide_ar.html: replace the broken body with well-formed sections (h2/h3, .card, ol.steps), fixing all stray '</ol></div>' and filling every section with its Arabic purpose and steps,: done - Rewrote docs/user_guide_ar.html (package P2, step S2): every section that was an empty heading followed by a stray '</ol></div>' now has a well-formed .card with an Arabic purpose paragraph and an ol.steps list, covering all 14 chapters (auth, dashboard, AI workspace, financial advisor, employment/salary, balance & banks, certificates, fixed assets + sub-tabs, exchange rates & gold, expenses & cat

## Files changed (exact state)
- docs/user_guide_ar.html: written

## Verification
Overall: NOT VERIFIED (some checks did not run)
Checks: 1 passed, 0 failed, 9 skipped, 1 not run
Automated tests: pytest (dev_agent) SKIPPED; django tests SKIPPED
Browser E2E: NOT PERFORMED (no UI files changed, so it was not required)
- django check: PASSED
- makemigrations --check: SKIPPED - no matching files changed
- pyflakes: SKIPPED - no matching files changed
- pytest (dev_agent): SKIPPED - no matching files changed
- django tests: SKIPPED - no matching files changed
- eslint: SKIPPED - no matching files changed
- stylelint: SKIPPED - no matching files changed
- htmlhint: NOT RUN - could not start: [WinError 193] %1 is not a valid Win32 application
- prettier: SKIPPED - no matching files changed
- test mapping: SKIPPED - light verification is on: test mapping was not checked
- line limit (200): SKIPPED - light verification is on: file sizes were not checked

## Not run / open issues
- NOT RUN: htmlhint - could not start: [WinError 193] %1 is not a valid Win32 application
- Browser E2E, real model quality and anything not listed above as PASSED were not verified by this run.

Tokens (as reported by the provider): in 2562721, out 31644

## Agent's own summary (unverified claims)
- S1 done: inspected the full content inventory in ai/doc_engine/content/page_descriptions.json (1235 lines, ~95 sections: ai, settings tabs, auth, dashboard, financial-advisor, employment/salary, all-companies, balance, bank-certificates, fixed-assets + sub-tabs, exchange-rates, gold-price, expenses, expense-categories, reports, advanced-reports, budgets, import-data, billing-plans, dev-agent). Content is English; P2 must translate each section's purpose+steps into Arabic while building well-form
- Rewrote docs/user_guide_ar.html (package P2, step S2): every section that was an empty heading followed by a stray '</ol></div>' now has a well-formed .card with an Arabic purpose paragraph and an ol.steps list, covering all 14 chapters (auth, dashboard, AI workspace, financial advisor, employment/salary, balance & banks, certificates, fixed assets + sub-tabs, exchange rates & gold, expenses & categories, reports + advanced, budgets/recurring/import/billing plans, all settings tabs, dev agent), 
