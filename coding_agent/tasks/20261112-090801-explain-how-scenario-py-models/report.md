# Task 20261112-090801-explain-how-scenario-py-models
Goal: Explain how scenario.py models a what-if financial scenario.
Status: ANSWERED

## Answer (no file changes were made)
scenario.py defines a what-if financial scenario as two models in core/models/scenario.py:

1. **Scenario** — a named, user-owned container (owner FK, name, description, is_baseline_pinned flag, created_at/updated_at). It holds no money itself; it is just a set of assumed future events. `to_dict()` serializes it together with its events.

2. **ScenarioEvent** — one assumed life event attached to a Scenario, with:
   - `event_type`: a fixed choice list (house, car, salary_change, marriage, child, retirement, inheritance, medical, business, job_loss)
   - `event_date`: when it happens
   - `params`: a free-form JSONField holding event-specific numbers (e.g. purchase_price, down_payment, monthly_installment, salary_change_pct, one_time_cost, lump_sum_amount)
   - `order`: sequencing.

**How it becomes a what-if calculation:** the model is purely declarative; the translation happens in `core/services/financial_advisor/scenario_planner_service/overrides.py` (`OverridesMixin._events_to_overrides`). For each event it computes a month index (1–12) relative to today and maps `params` onto forecast override keys: `monthly_salary_scale`/`monthly_salary_delta`, `monthly_expense_delta`, `lump_sum_outflows`/`lump_sum_inflows` (each tagged with its month_index), plus tracked `added_debt` and an optional `scenario_target_age` (from retirement events). Examples: house/car → down payment as a lump outflow, installments+maintenance as expense delta, (price−down payment) as added debt; salary_change → scale or delta; inheritance → lump inflow; job_loss → a lump outflow of lost salary; business → capital outflow plus monthly profit as salary delta.

Then in `payload_scenarios.py` (`build_scenarios`), those overrides feed `WealthGrowthForecastService.forecast_with_overrides("expected", overrides)` to produce an alternative net-worth series, which is compared against the baseline and scored through RiskAnalysisService, GoalPlanningService, retirement readiness, cash coverage, etc. So the model captures *what* the user imagines (typed events + params), while the service layer translates it into numeric overrides driving the forecast comparison.

## Work done

## Files changed (exact state)
- none

## Verification
Not applicable: no files were changed.

## Not run / open issues
- Browser E2E, real model quality and anything not listed above as PASSED were not verified by this run.

Tokens (as reported by the provider): in 29758, out 757
