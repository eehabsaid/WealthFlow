# Task 20261112-104300-explain-how-reminderrule-decid
Goal: Explain how ReminderRule decides which owners get notified and how duplicate reminders are prevented.
Status: ANSWERED

## Answer (no file changes were made)
ReminderRule decides who is notified through its owner ForeignKey (core/models/reminders.py:10). The scheduled job _run_reminders_for_all_owners (core/services/shared/scheduler_service.py:15) collects distinct owner_ids from ReminderRule.objects.filter(is_active=True), then calls ReminderAutomationService().evaluate(owner) per user. Inside evaluate (core/services/shared/reminder_automation_service/__init__.py:48), only rules with owner=owner and is_active=True are processed, and each rule-type mixin only touches that owner's assets (e.g. BankCertificate.objects.filter(owner=rule.owner, ...) in certificate_insurance_mixin.py:15). So each user only ever sees reminders for their own rules and their own child rows.

Duplicate prevention uses the ReminderLog table (core/models/reminders.py:70). It has unique_together = ["rule", "related_model", "related_id", "fired_on"] (line 82). Each mixin fires a reminder via ReminderLog.objects.get_or_create(rule=rule, related_model=..., related_id=..., fired_on=today, defaults={"message": ...}) (e.g. certificate_insurance_mixin.py:26, salary_custom_mixin.py:41). Because of the uniqueness constraint, the same rule + related object + calendar day can only ever produce one log row, so re-running the scheduler on the same day does not create a second notification for the same item; a new log row appears only on a later day or for a different related object.

## Work done

## Files changed (exact state)
- none

## Verification
Not applicable: no files were changed.

## Not run / open issues
- Browser E2E, real model quality and anything not listed above as PASSED were not verified by this run.

Tokens (as reported by the provider): in 32007, out 686
