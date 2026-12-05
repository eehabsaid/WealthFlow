# Task 20261112-104102-explain-how-a-what-if-scenario
Goal: Explain how a what-if scenario event (ScenarioEvent) actually changes the projected numbers when it's applied.
Status: ANSWERED

## Answer (no file changes were made)
A ScenarioEvent never touches the math itself — it's a declarative row (event_type, event_date, params) that gets translated into forecast overrides, which are then applied to a copy of the portfolio before the standard series builder runs. The chain is:

1. **Translation** — `ScenarioPlannerService._events_to_overrides()` (core/services/financial_advisor/scenario_planner_service/overrides.py) walks each event and maps it to override keys:
   - `house`/`car`: down_payment → `lump_sum_outflows[{month_index, amount}]`; monthly_installment (+ maintenance for cars) → `monthly_expense_delta`; (price − down_payment) → `added_debt` (returned separately, not an override).
   - `salary_change`: percentage → `monthly_salary_scale *= (1+pct/100)`; fixed → `monthly_salary_delta += amt`.
   - `marriage`/`child`/`medical`: one_time_cost → lump outflow; new_monthly_expense / ongoing cost → `monthly_expense_delta`.
   - `inheritance`: lump_sum_amount → `lump_sum_inflows`.
   - `business`: capital_investment → lump outflow; monthly_net_profit → `salary_delta`.
   - `job_loss`: duration_months × monthly_salary → one lump outflow (approximation).
   - `retirement`: sets `scenario_target_age` (returned, used later for retirement readiness, not the series).
   The event's month_index is computed relative to today and clamped to 1..12. Only non-default values are emitted into the overrides dict.

2. **Application** — `WealthGrowthForecastService.forecast_with_overrides("expected", overrides)` (core/services/financial_advisor/wealth_growth_forecast_service/overrides.py) makes a shallow copy of the portfolio (never mutating the original), computes `salary_delta_per_month = base_salary*(scale−1) + salary_delta` and the expense delta, then rewrites `cash_timeline`: for each month it adds the cumulative monthly delta and applies any lump outflow/inflow whose month_index matches that month, writing new `ending_cash` values. With no existing timeline it synthesizes one starting at 0. Finally it delegates to the unmodified `_build_series(portfolio, scenario)` — so with empty overrides the output is identical to the baseline.

3. **Comparison** — `build_scenarios()` (payload_scenarios.py) takes the last point of that series as `net_worth_12m`, derives adjusted salary/income/expenses, adds `added_debt` to the baseline debt, recomputes risk score, cash coverage, goal-achievement % and retirement readiness (using `scenario_target_age` if set), and emits the per-scenario dict with its `series` and `events`.

So an event changes projected numbers by (a) shifting the monthly cash delta (salary/expense scales and deltas), (b) injecting lump-sum hits or gains at a specific month in the cash timeline, and (c) contributing extra debt and a target age that feed the derived metrics — all computed on a copy, so the baseline is untouched.

## Work done

## Files changed (exact state)
- none

## Verification
Not applicable: no files were changed.

## Not run / open issues
- Browser E2E, real model quality and anything not listed above as PASSED were not verified by this run.

Tokens (as reported by the provider): in 65619, out 1183
