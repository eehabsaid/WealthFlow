# Task 20261113-063514-explain-how-evaluate-vehicle-l
Goal: Explain how _evaluate_vehicle_license_expiry in core/services/shared/reminder_automation_service/vehicle_property_mixin.py creates a reminder.
Status: ANSWERED

## Answer (no file changes were made)
_evaluate_vehicle_license_expiry (vehicle_property_mixin.py:13-46) creates a reminder in four steps:

1. Window: target = today + timedelta(days=rule.days_before). It only considers vehicles whose license_expiry_date falls between today and target (inclusive), i.e. expiring within the rule's lead-time window and not already expired (license_expiry_date__gte=today, lines 15-20).

2. Query: VehicleDetails.objects.select_related("asset").filter(asset__owner=rule.owner, ...) — only the rule owner's vehicles (lines 16-20).

3. Message + persistence: for each match it computes days_left = (license_expiry_date - today).days, builds the message "Vehicle license for {asset_name} ({plate_number}) expires in {days_left} day(s) on {date}." (asset name falls back to "Unknown", plate to "-"), then calls ReminderLog.objects.get_or_create(rule=rule, related_model="VehicleDetails", related_id=vehicle.id, fired_on=today, defaults={"message": message}). The (rule, related_model, related_id, fired_on) lookup key makes it idempotent — re-running the same rule on the same day returns the existing log row instead of duplicating it (lines 21-33).

4. Result: it appends a dict per vehicle to reminders with rule_id, rule_name, rule_type, message, related_id, link="fixed-assets" (deep link for the UI) and days_left, and returns the list (lines 34-46). No new Reminder/asset row is modified — the only write is the ReminderLog entry.

## Work done

## Files changed (exact state)
- none

## Verification
Not applicable: no files were changed.

## Not run / open issues
- Browser E2E, real model quality and anything not listed above as PASSED were not verified by this run.

Tokens (as reported by the provider): in 6231, out 444
