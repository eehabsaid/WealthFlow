# Task 20261112-142725-explain-how-core-services-acco
Goal: Explain how core/services/account/deletion.py removes a user's data.
Status: ANSWERED

## Answer (no file changes were made)
core/services/account/deletion.py implements a two-phase, soft-then-hard account deletion:

1. **Scheduling (soft delete) — `schedule_deletion(user, actor)`**: It gets the user's `UserProfile` via `AuthWorkflowService.get_profile`, sets `profile.deletion_requested_at = now` (only once, preserving the original request time), stores the previous status in `status_before_deletion`, sets `account_status = "pending_deletion"`, and deactivates the auth `User` (`is_active = False`). No data is removed yet. It records an audit event `account_deletion_scheduled` and returns the purge date. Callers must first check `deletion_blocker(user)`, which prevents the last active admin (superuser or `profile.is_sysadmin`) from deleting themselves so the platform always keeps an active admin.

2. **Restoration — `restore_user(user, actor)`**: Cancels a pending deletion by clearing `deletion_requested_at` and restoring the pre-deletion status. If the account was `active` before, it re-enables it via `AuthWorkflowService.enable_user`; otherwise it returns the account to its earlier (e.g. disabled/rejected) status without re-activating it, so self-service restore can't bypass an earlier admin decision. `restore_needs_admin(user)` flags accounts that weren't active before deletion, requiring an admin to restore them. `is_pending_deletion(user)` always reads the DB (not the possibly-cached `user.profile`) to avoid stale state.

3. **Purge (irreversible) — `purge_due_users(now)`**: A scheduled job that finds every user whose `deletion_requested_at` is older than the retention grace period (`grace_days()` from `core.constants.account_retention`), skips (and logs) the last active admin, and calls `purge_user(user)` for the rest.

4. **`purge_user(user)`**: Inside a single `transaction.atomic()`, it first deletes the rows that FK cascades would NOT cover — computed by the shared ownership rules in `core/services/account/scope.py` (`owned_queryset(model, user)`), so export and deletion use the same scope:
   - `Document` — reached via GenericFK (fixed-asset documents) or `uploaded_by`, not by a plain owner FK;
   - `CurrencyExchange` — linked through balances (`from_balance__owner` / `to_balance__owner`) rather than only `user`;
   - `AIPrompt` and the four django-axes models (`AccessAttempt`, `AccessAttemptExpiration`, `AccessFailureLog`, `AccessLog`) — keyed by username/parent, not an owner FK.
   It records the delete counts per model, then calls `user.delete()`, whose FK cascades remove everything else the user owns (balances, expenses, assets, profile, etc.). A warning with the counts is logged.

In short: disable + mark pending (data intact, restorable) → after the grace period, delete the non-cascade rows (documents, currency exchanges, AI prompts, axes logs) via the same ownership classification used for data export, then delete the `User` so Django cascades the rest — all in one transaction.

## Work done

## Files changed (exact state)
- none

## Verification
Not applicable: no files were changed.

## Not run / open issues
- Browser E2E, real model quality and anything not listed above as PASSED were not verified by this run.

Tokens (as reported by the provider): in 12038, out 765
