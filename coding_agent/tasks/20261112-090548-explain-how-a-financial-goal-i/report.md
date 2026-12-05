# Task 20261112-090548-explain-how-a-financial-goal-i
Goal: Explain how a financial goal is modeled and how progress toward it is calculated.
Status: ANSWERED

## Answer (no file changes were made)
A financial goal is modeled by the `Goal` model in `core/models/goals.py`. Key fields: `owner` (FK to the user), `name`, `goal_type`, `target_amount` (Decimal 18,2), `currency` (FK to Currency, nullable), `target_date` (nullable date), `current_saved_amount` (Decimal 18,2, default 0), `linked_asset` (optional FK to FixedAsset), `priority` (High/Medium/Low), `notes`, and timestamps. Ordering is by `target_date` then `id`. So a goal is essentially: a target sum in a given currency to be reached by a date, optionally tied to a fixed asset.

Progress is calculated in `core/services/financial_advisor/goal_planning_service/calculations.py` (`GoalCalculationMixin._goal_calc`):
1. Currency conversion: it looks up the latest exchange rate for the goal's currency (falling back to the owner's base currency via `get_user_base_code`) from `self._net_worth_service.portfolio_components()` rates, and converts both `target_amount` and `current_saved_amount` into the base currency (`target_amount_base`, `current_saved_base`).
2. Remaining = max(0, target_base - saved_base).
3. progress_pct = 100 if target <= 0, else min(100, saved/target * 100).
4. months_left is computed from `target_date` vs today (year/month difference, +1 if target day > today day, clamped to >= 0).
5. monthly_required = remaining / months_left (or the full remaining if no months left); monthly_surplus = monthly_capacity_base - monthly_required, where monthly capacity is total monthly income minus monthly expenses from the certificate forecast payload (or an override).
6. Status classification (`_status_for_goal`): "achieved" if remaining <= 0; "critical" if overdue with remaining > 0; "on_track" if surplus >= 0 and progress >= 65%; "watch" if surplus >= 0; else "at_risk".

The overall progress across goals is aggregated in `summary_and_distribution.py` as `overall_progress_pct = min(100, total_saved/total_target*100)`. Note: `current_saved_amount` is a stored field on the Goal itself (not derived from BalanceEntries), and the calculations use float internally for these advisory computations, though stored money remains Decimal.

I did not run tests or verify these paths execute; I only read the model and calculation code.

## Work done

## Files changed (exact state)
- none

## Verification
Not applicable: no files were changed.

## Not run / open issues
- Browser E2E, real model quality and anything not listed above as PASSED were not verified by this run.

Tokens (as reported by the provider): in 11901, out 746
