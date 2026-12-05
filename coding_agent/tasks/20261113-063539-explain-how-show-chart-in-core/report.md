# Task 20261113-063539-explain-how-show-chart-in-core
Goal: Explain how show_chart in core/ai_pack/actions/charts.py decides which chart to build.
Status: COMPLETED

## Work done
- P1 Locate and read the charts action file: done - Explained show_chart's decision logic in core/ai_pack/actions/charts.py (lines 53-71), no files changed. show_chart (1) reads params['chart'] and validates it against the _BUILD dispatch dict (line 50) whose keys are the three allowed charts from CHARTS (line 14): expenses_by_category, expenses_by_month, salary_by_month; an unknown value returns an error listing the choices (line 56) — the model o

## Files changed (exact state)
- none

## Verification
Overall: NOT VERIFIED (nothing ran)
Checks: 0 passed, 0 failed, 1 skipped, 0 not run
Automated tests: no automated test step was configured for these files
Browser E2E: NOT PERFORMED (no UI files changed, so it was not required)
- checks: SKIPPED - no files were written

## Not run / open issues
- Browser E2E, real model quality and anything not listed above as PASSED were not verified by this run.

Tokens (as reported by the provider): in 8468, out 1064

## Agent's own summary (unverified claims)
- Explained show_chart's decision logic in core/ai_pack/actions/charts.py (lines 53-71), no files changed. show_chart (1) reads params['chart'] and validates it against the _BUILD dispatch dict (line 50) whose keys are the three allowed charts from CHARTS (line 14): expenses_by_category, expenses_by_month, salary_by_month; an unknown value returns an error listing the choices (line 56) — the model only picks a chart, never supplies numbers. (2) Parses optional params['month'] (lines 57-63): invali
