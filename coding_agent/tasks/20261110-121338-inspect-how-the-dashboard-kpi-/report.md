# Task 20261110-121338-inspect-how-the-dashboard-kpi-
Goal: Inspect how the dashboard KPI cards are rendered. Do not modify anything. Explain the relevant files and relationships.
Status: ANSWERED

## Answer (no file changes were made)
Dashboard KPI cards are rendered entirely client-side in static JS, styled by a shared CSS sheet. Key files and relationships:

1. static/js/expenses/dashboard.js (165 lines) — the main example. `renderExpenses()` fetches `/api/expenses/?year=&month=`, `/api/expense-categories/`, `/api/currencies/`, `/api/banks/` in parallel (lines 63-72), computes KPIs in JS (totalExp = sum of `amount_base`, avgDaily = totalExp / day of month, topCat via `getTopCategory(entries)`, entries.length), then injects a Bootstrap grid `<div class="row g-3 mb-4">` with four `<div class="kpi-card">` blocks (lines 99-133). Each card has the same inner structure: `.kpi-icon` (Bootstrap icon), `.kpi-label` (with `data-i18n` key), `.kpi-value` (the number/name), `.kpi-sub` (context line). Per-card color is set via inline CSS custom properties `--kpi-accent`/`--kpi-bg` (red/yellow/primary/green). Values are formatted with `fmt()` and currency via `baseCurrencyCode()`; i18n is applied afterwards by `applyTranslations()` (line 163).

2. static/css/cards/kpi_panels.css (87 lines) — the shared card styling. It styles `.kpi-card` (background, border, radius, shadow, hover lift, top edge light effect) and the inner elements: `.kpi-card .kpi-label` (11px uppercase), `.kpi-card .kpi-value` (clamp(20px,1.8vw+14px,26px), weight 800), `.kpi-card .kpi-sub` (12px muted). So all KPI cards across the app get identical sizing from this one file.

3. The same `.kpi-card` pattern is reused across many pages, all following the same markup contract (kpi-label/kpi-value/kpi-sub + optional --kpi-accent): static/js/balance/overview.js, balance/forecasts.js, balance/allocation.js, balance/recommendations.js, static/js/exchange_rates/rates_render.js, static/js/gold_price/index.js, static/js/reports/charts.js, static/js/reports/index/data.js, static/js/salary/dashboard_render.js, static/js/advanced_reports/index.js. A few variants exist (`.goal-kpi-card`, `.overview-kpi-card`) but the core is `.kpi-card`.

4. static/js/balance/dashboard.js is just a 2-line stub ("use strict";), not a real renderer.

Relationships: page JS → fetch API → compute KPIs in JS → build `.kpi-card` HTML template strings → `applyTranslations()` fills `data-i18n` keys from static/i18n/*.json → CSS from static/css/cards/kpi_panels.css styles the result. No Django template renders the cards; the backend only supplies JSON data.

No files were modified (read-only inspection). I did not run any tests or browser checks.

## Work done

## Files changed (exact state)
- none

## Verification
Not applicable: no files were changed.

## Not run / open issues
- Browser E2E, real model quality and anything not listed above as PASSED were not verified by this run.

Tokens (as reported by the provider): in 57669, out 1178
