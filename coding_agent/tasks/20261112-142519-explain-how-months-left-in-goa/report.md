# Task 20261112-142519-explain-how-months-left-in-goa
Goal: Explain how _months_left in goal_planning_service/calculations.py handles a past or missing target date.
Status: ANSWERED

## Answer (no file changes were made)
_months_left (core/services/financial_advisor/goal_planning_service/calculations.py:27-33) returns 0 for both cases. A missing target date (None) hits the `if not target: return 0` guard, so a goal with no target_date is treated as having zero months left. A past target date is never returned negatively: months are computed as (target.year - today.year) * 12 + (target.month - today.month), with +1 only if target.day > today.day, and the result is clamped by `max(0, months)`. Downstream, _status_for_goal maps months_left <= 0 with remaining > 0 to "critical" (overdue), and _goal_calc sets monthly_required to the full remaining amount (not divided) when months_left <= 0.

## Work done

## Files changed (exact state)
- none

## Verification
Not applicable: no files were changed.

## Not run / open issues
- Browser E2E, real model quality and anything not listed above as PASSED were not verified by this run.

Tokens (as reported by the provider): in 5891, out 239
