# Task 20261113-063526-explain-how-property-tax-due-d
Goal: Explain how _property_tax_due_date in core/services/shared/reminder_automation_service/vehicle_property_mixin.py computes a due date.
Status: ANSWERED

## Answer (no file changes were made)
_property_tax_due_date(self, year) (line 107-121) builds a date from two AppSettings:
1. month = _clamp_int(AppSettings.get("property_tax_due_month", "3"), default=3, min_value=1, max_value=12) — the tax month, clamped to 1-12 (default 3).
2. max_day = monthrange(year, month)[1] — the actual number of days in that month for the given year (e.g. 28/29 in February).
3. day = _clamp_int(AppSettings.get("property_tax_due_day", "31"), default=31, min_value=1, max_value=max_day) — the tax day, clamped to 1..max_day so an invalid day (e.g. 31 in a 30-day month) is pulled down to the last valid day of the month (default 31).
4. It returns date(year, month, day).

So the due date is the configured property-tax month/day for the current year, with the day auto-corrected to the last day of that month when the configured day doesn't exist. _clamp_int (defined in salary_custom_mixin.py:117) parses the raw setting to an int, falling back to the default when invalid, then clamps into [min_value, max_value].

This is used in _evaluate_property_tax_reminder: it computes due_date for today.year, skips if due_date < today or due_date > today + rule.days_before, then fires a reminder for each owned Real Estate FixedAsset whose country is in the allowed list (property_tax_countries setting).

## Work done

## Files changed (exact state)
- none

## Verification
Not applicable: no files were changed.

## Not run / open issues
- Browser E2E, real model quality and anything not listed above as PASSED were not verified by this run.

Tokens (as reported by the provider): in 13022, out 553
