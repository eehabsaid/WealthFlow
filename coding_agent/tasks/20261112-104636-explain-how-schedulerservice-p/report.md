# Task 20261112-104636-explain-how-schedulerservice-p
Goal: Explain how SchedulerService prevents a job from running twice if the scheduler restarts mid-run.
Status: ANSWERED

## Answer (no file changes were made)
Short answer: SchedulerService itself does NOT prevent a double run — it's just a registry (core/services/shared/scheduler_service.py: SchedulerService.run_job / run_all) that dispatches to a runner function and collects ScheduledJobResult dicts. There is no lock, no "last run" bookkeeping, and no resume state in it. If the process dies mid-run and a new scheduler starts, the job simply runs again from the top; run_all even isolates failures per job (try/except per job_id) but has no dedup.

What actually prevents a job from applying its effect twice is the idempotency of each runner's underlying service, built on state checks plus DB transactions:
1. Certificate maturity (certificate_automation_service.py:26-50): inside transaction.atomic() it locks rows with select_for_update(), then skips any certificate already closed ("_is_closed" check) before setting status. A re-run finds no open, matured certificates left to close, so it's a no-op.
2. Reminders (reminder_automation_service/__init__.py:48-56): evaluate() runs under transaction.atomic() over each owner's active ReminderRule rows; each mixin decides whether a reminder is due based on current rule/asset state, so a restarted run re-evaluates against the same committed state.
3. Exchange rates (exchange_rate_service.py:63-84): refresh is a full replace — it deletes all ExchangeRate rows and recreates them inside one atomic transaction, so a partial run either commits a complete set or rolls back entirely; re-running just produces the same set again.

So the guarantee is "safe to run twice" (idempotent runners + atomic transactions + row locks), not "run exactly once". SchedulerService's only structural contribution is that each job is an independent unit in run_all, so a crash in one job doesn't corrupt the others' results.

## Work done

## Files changed (exact state)
- none

## Verification
Not applicable: no files were changed.

## Not run / open issues
- Browser E2E, real model quality and anything not listed above as PASSED were not verified by this run.

Tokens (as reported by the provider): in 65050, out 1231
