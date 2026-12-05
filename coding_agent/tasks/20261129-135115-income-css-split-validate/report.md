# Report — Income report CSS split + validate green (2026-11-29)

## Goal
Fix the 66 `npm run validate` errors (Stylelint `rule-empty-line-before` x6, income_report.css over the 200-line limit, Prettier check failing on 11 files) and deliver clean code.

## What was done
1. **Split `static/css/features/income_report.css` (220 lines) into 4 files by section:**
   - `income_report.css` — 179 lines (filters, chips, buttons)
   - `income_report_cards.css` — 195 lines (KPI cards, source cards, chart cards)
   - `income_report_tables.css` — 140 lines (tables, rows, badges, empty state)
   - `income_report_drawer.css` — 117 lines (drawer + media queries)
   - All 4 registered in `static/css/main/index.css`.
   - Verified rule-by-rule against a backup: **99/99 selectors preserved, 0 missing, 0 extra**.
2. **`content.js` was 202 lines** — moved `_incomeChartsShell()` into `charts.js` (content.js 179, charts.js 180). Confirmed `byMonthSrc` is used (charts_compare.js:17) — kept.
3. **Prettier `--write`** on the 11 unformatted files.
4. **`npm run validate` — fully green:** ESLint 0 errors, Stylelint 0 errors, HTMLHint 19 files 0 errors, Prettier "All matched files use Prettier code style!".

## Files changed
- static/css/features/income_report.css (edited)
- static/css/features/income_report_cards.css (new)
- static/css/features/income_report_tables.css (new)
- static/css/features/income_report_drawer.css (new)
- static/css/main/index.css (edited)
- static/js/advanced_reports/income/content.js (edited)
- static/js/advanced_reports/income/charts.js (edited)
- coding_agent/tasks/20261129-135115-income-css-split-validate/ (new)
- coding_agent/memory/tasks.jsonl, coding_agent/memory/lessons.md (appended)

## Not run / not changed
- Django test suite and E2E were not re-run this task (CSS/JS move only; income E2E was 15/15 and full E2E 322/0 earlier today).
- AGENTS.md and HERMES_PROMPT.md: reviewed, no changes needed, neither touched.
