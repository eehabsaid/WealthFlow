# Task 20261112-090606-explain-how-reminders-py-sched
Goal: Explain how reminders.py schedules and triggers a reminder.
Status: ANSWERED

## Answer (no file changes were made)
Reminders work in two layers — scheduling (when they get checked) and triggering (deciding which rules fire).

**Scheduling**
- `core/services/shared/scheduler_service.py` registers a job named `"reminders"` (label "Automatic reminders") whose runner is `_run_reminders_for_all_owners(today)`. `SchedulerService.run_job("reminders")` / `run_all()` invoke it — the service itself contains no cron/APS logic, it's a job registry the scheduler runs.
- `_run_reminders_for_all_owners` finds every distinct owner that has at least one `is_active=True` `ReminderRule`, and for each owner calls `ReminderAutomationService().evaluate(owner, today=today)`, collecting all reminder dicts into one result `{"reminders": [...], "count": n}`.

**Triggering (evaluation)**
- `core/services/shared/reminder_automation_service/__init__.py`: `ReminderAutomationService.evaluate(owner, today)` takes `today = today or timezone.localdate()`, iterates the owner's active `ReminderRule` rows inside a `transaction.atomic()`, and dispatches each rule to a per-type method via `_evaluate_rule` based on `rule.rule_type`.
- The concrete logic lives in mixins: `certificate_insurance_mixin.py` (cert_maturity, insurance_expiry), `vehicle_property_mixin.py` (vehicle_license_expiry, property_tax_reminder), `salary_custom_mixin.py` (salary_unpaid, salary_day, custom).
- Examples of the firing logic:
  - `cert_maturity`: fires for each active `BankCertificate` whose `expiry_date` is between `today` and `today + rule.days_before`; message includes bank, amount, days left.
  - `salary_day` / `custom`: computes a trigger day from `rule.salary_trigger` + `rule.salary_day` via `_salary_trigger_day` (day_of_month, days_before_eom, days_after_som); fires only when `today.day >= trigger_day`.
  - `salary_unpaid`: fires on/after the trigger day if any active `Company` has no `SalaryEntry` for the current month or one with `paid == 0`.

**Deduplication**
- Each fired reminder is recorded with `ReminderLog.objects.get_or_create(rule=..., related_model=..., related_id=..., fired_on=today, defaults={"message": ...})`. The `ReminderLog` model (`core/models/reminders.py`) has `unique_together = [rule, related_model, related_id, fired_on]`, so the same rule+entity can only log once per day — the job is effectively idempotent per day.

**Data model**
- `ReminderRule` (`core/models/reminders.py`) is the fully configurable rule: owner, name, `rule_type` (choices in `core.constants.REMINDER_TYPE_CHOICES`), `is_active`, plus type-specific fields (`days_before`, `salary_trigger`, `salary_day`, `salary_message`). `ReminderLog` stores fired instances.
- Rules are created/edited/deleted via the AI action layer `core/ai_pack/actions/reminder.py` (`propose`/`execute`), not by the scheduler.

So: the scheduler periodically runs the `reminders` job → for each user with active rules, `ReminderAutomationService.evaluate` checks each rule type against today's date and related objects → matching reminders are returned and stamped in `ReminderLog` to prevent duplicate firing on the same day.

## Work done

## Files changed (exact state)
- none

## Verification
Not applicable: no files were changed.

## Not run / open issues
- Browser E2E, real model quality and anything not listed above as PASSED were not verified by this run.

Tokens (as reported by the provider): in 60960, out 1208
