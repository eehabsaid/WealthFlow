# Income tab E2E fix — report

## Goal
The Advanced Reports -> Income tab crashed on first render and its E2E export steps failed. Fix it, get the income E2E module and the FULL E2E suite to a clean pass, and leave `db.sqlite3` at git HEAD.

## Root causes (2 real bugs)
1. **First-render crash.** `window._incomeCharts` was only ever *assigned* (`income/content.js:151`, `income/charts.js`) and never *initialized*. On the very first render, `_incomeRenderContent` ran `window._incomeCharts.forEach((c) => c.destroy())` (`content.js:150`) before any chart existed → `TypeError: Cannot read properties of undefined (reading 'forEach')` at `income/index.js:136`.
2. **E2E navigation.** `tests/modules/reports_income.py` called `renderAdvancedReports('income')` directly without navigating the router. The router's active route was still the earlier page, so when the test switched language the router re-rendered that old route and wiped the income DOM — `#incomeBtnXlsx` / `#incomeBtnPdf` were not found and the Excel/PDF export steps FAILED. The real app always arrives via `navigate('advanced-reports')` (sidebar), so this only broke the test.

## Fixes
- `static/js/advanced_reports/income/index.js` — in `renderIncomeReport`, added `window._incomeCharts = [];` right after `window._incomeState = _incomeDefaults(first);` (alongside the existing `_incomeData` init), so the charts list always exists before `_incomeRenderContent` runs.
- `tests/modules/reports_income.py` — before `renderAdvancedReports('income')`, the test now runs `navigate('advanced-reports')` and waits, matching the real sidebar flow so the router's active route is correct.

## Verification (all run for real)
- Income E2E module (`scripts/run_full_e2e.py --mode=module --module=reports`): **15/15 steps PASS, 0 failed** — including "Income Excel export" and "Income PDF export" (file sizes verified >0).
- **FULL E2E suite** (`scripts/run_full_e2e.py --headless`): **322 passed, 0 failed — 100% clean pass.** Harness confirmed the production database was untouched and the disposable test DB removed.
- `db.sqlite3` had been left differing from git HEAD by an earlier run; restored it via read-only `git show HEAD:db.sqlite3` + file write. SHA-256 now `475bb3c8…` — byte-identical to the HEAD blob; `git status` clean for the file.

## Files changed
- `static/js/advanced_reports/income/index.js` (1 line added)
- `tests/modules/reports_income.py` (navigate before income sub-tab)

## Not changed
- No service/API/i18n/model changes — the income feature itself was already correct; only the uninitialized charts variable and the test's navigation were wrong.
- Docs (inventory, page descriptions, screenshots) were already in place from the original income task and were unaffected.
