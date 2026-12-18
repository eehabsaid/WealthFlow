# WealthFlow

WealthFlow is a Django-based personal finance and wealth tracking application.

## Project Rename

This project has been renamed to WealthFlow.
The Django project package is now `wealthflow`, and the user-facing application branding has been updated accordingly.
## Financial Advisor calculations

Every Financial Advisor tab, the Balance page, the AI assistant and the exports read the same numbers. Tunable values live in one place: `core/services/financial_advisor/advisor_config.py`. Each value can be overridden with a Django setting (`ADVISOR_<NAME>`) or an environment variable (`WEALTHFLOW_ADVISOR_<NAME>`).

- **Monthly expense baseline:** the average of the last 3 full calendar months. Months with no spending count as zero. Asset renovation, acquisition, furniture and credit-card payment mirror rows are excluded, because they are one-off entries or are already counted as purchases. With fewer full months, the available full months are used; with none, the current month is scaled to a full month.
- **Liquid assets:** cash + bank balances + certificates. Gold is not included, and projected rows are not counted as cash.
- **Coverage (emergency fund) months:** liquid assets divided by the monthly expense baseline, through ONE function (`shared/coverage.py`, one decimal). Overview, Risk, Portfolio, What-If (baseline and adjusted), Scenario Planner, the Balance page and the AI all show the same number. Shown as "n/a" when there is no expense data.
- **Spending alert (Overview):** warns when this month so far already exceeds one full usual (baseline) month by the configured margin, or, after the configured number of days, when the run-rate projection does. Wording always says "your usual month", never "last month". Thresholds: `OVERVIEW_SPENDING_*` in the advisor config.
- **Percentages and counts:** one formatter (at most one decimal, locale aware, Arabic digits respected); goal counts are whole numbers and all four states (achieved, on track, needs attention, at risk) are shown.
- **Mortgage:** a liability, not negative cash. It is shown with its remaining balance, end date and monthly installment. Net worth is assets minus liabilities.
- **Allocation:** percentages use gross assets, so they add up to 100%. Liabilities and equity are shown separately.
- **Goals:** capacity is monthly income minus the expense baseline minus the mortgage installment. Goals are funded in priority order, then by target date. A goal in a currency without an exchange rate is shown as unknown, with a warning.
- **Risk:** six categories, each with a weight. The headline score is the weighted sum of the breakdown. Scores change continuously, with no sudden jumps. What-if cards use the same calculation as the headline score.
- **Wealth growth:** monthly series on a fixed grid (month 0 is today). Reallocating to gold is zero-sum against cash. Matured certificates are reinvested or paid out, as chosen. Gold growth is capped and fades over time.
- **Cash flow:** the current month counts only its remaining days. A mortgage stops at its end date and never exceeds its remaining balance. Warnings cover negative balances, large expenses in the warning window, and missing exchange rates.
- **Performance:** moving averages use calendar days and only start once the history covers the full window. Trends show "n/a" when there is not enough history.

Tests that guard these rules live in `core/tests/financial_advisor/`.

## How to add a theme

A theme is one folder of CSS files (each under 200 lines). Nothing else changes.

1. Copy the folder `static/css/themes/dark/` (or `light/`) to `static/css/themes/<id>/`. The folder name is the theme id (lowercase letters, digits, `-`, `_`). Files load in name order.
2. In every new file change the selector to `[data-theme="<id>"]` and set the values. In `1-base.css` set `--theme-mode` (`dark` or `light`, this drives Bootstrap and the browser colour scheme), `--theme-icon` (shown on the theme button) and `--theme-order` (position in the cycle). Every theme must define every token.
3. Add the display name as `theme_name_<id>` in `static/i18n/en.json`, `ar.json`, `fr.json` and `de.json`.

The theme then appears on the theme button, on the login, signup and legal pages, in Settings > Documentation (theme list and "All Themes") and in the E2E tests, with no edit to any other CSS, JS, HTML or Python file. Colours in code are never written as literals: use a token from the theme files or a palette colour (`rgb(var(--pal-...))`). `core/tests/design_system/test_themes.py` fails on a hardcoded colour, a theme-id selector outside the theme files, a missing token or a missing theme name.

