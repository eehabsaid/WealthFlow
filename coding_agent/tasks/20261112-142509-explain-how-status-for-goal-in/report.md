# Task 20261112-142509-explain-how-status-for-goal-in
Goal: Explain how _status_for_goal in goal_planning_service/calculations.py decides a goal's status.
Status: ANSWERED

## Answer (no file changes were made)
_status_for_goal (calculations.py:35-44) returns a (status, status_key) tuple by checking four inputs in priority order: remaining, progress_pct, monthly_surplus, months_left. 1) If remaining <= 0 → "achieved" / goal_planning_status_achieved — the goal is fully saved. 2) Else if months_left <= 0 (and remaining > 0) → "critical" / goal_planning_status_overdue — past the target date with money still missing. 3) Else if monthly_surplus >= 0 AND progress_pct >= 65 → "on_track" / goal_planning_status_on_track — you can afford the required saving and are more than 65% there. 4) Else if monthly_surplus >= 0 → "watch" / goal_planning_status_needs_attention — you can afford it but progress is below 65%. 5) Otherwise (monthly_surplus < 0) → "at_risk" / goal_planning_status_at_risk — monthly capacity is below what's required. The inputs come from _goal_calc (lines 53-88): remaining = max(0, target_amount_base - current_saved_base); progress_pct = current_saved/target*100 capped at 100 (100 when target <= 0); months_left from _months_left (whole months until target_date, 0 if none); monthly_surplus = monthly_capacity_base - monthly_required, where monthly_required = remaining/months_left (or all of remaining if no months left). So status is decided purely by whether the goal is complete, overdue, affordable-with-good-progress, affordable-but-behind, or unaffordable.

## Work done

## Files changed (exact state)
- none

## Verification
Not applicable: no files were changed.

## Not run / open issues
- Browser E2E, real model quality and anything not listed above as PASSED were not verified by this run.

Tokens (as reported by the provider): in 4677, out 421
