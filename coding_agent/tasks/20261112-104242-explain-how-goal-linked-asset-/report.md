# Task 20261112-104242-explain-how-goal-linked-asset-
Goal: Explain how Goal.linked_asset changes the progress calculation compared to a goal with no linked asset.
Status: ANSWERED

## Answer (no file changes were made)
It doesn't change the progress calculation at all. In `core/services/financial_advisor/goal_planning_service/calculations.py` (`GoalCalculationMixin._goal_calc`), progress is computed purely from the goal's own fields: `target_amount` and `current_saved_amount` (both converted to the user's base currency via the rate), i.e. `progress_pct = min(100, current_saved_base / target_amount_base * 100)`, with `remaining`, `monthly_required`, `monthly_surplus` and the status (`achieved`/`critical`/`on_track`/`watch`/`at_risk`) all derived from those plus `target_date` and the owner's monthly capacity. `linked_asset` is only read at the end as `linked_asset_name` for display.

Where `linked_asset` does matter:
1. Display: `Goal.to_dict()` and the goal-planning output include `linked_asset_id`/`linked_asset_name`.
2. Recommendations: `insights_and_recommendations.py` adds the `goal_planning_rec_optimize_linked_assets` recommendation if any goal with a linked asset is in `at_risk` or `critical` status.

So a goal with a linked asset is calculated identically to one without; the asset is never used as the source of the saved amount — the user must keep `current_saved_amount` up to date themselves. The only behavioral difference is the extra insight/recommendation and the name shown in the UI.

## Work done

## Files changed (exact state)
- none

## Verification
Not applicable: no files were changed.

## Not run / open issues
- Browser E2E, real model quality and anything not listed above as PASSED were not verified by this run.

Tokens (as reported by the provider): in 17962, out 646
