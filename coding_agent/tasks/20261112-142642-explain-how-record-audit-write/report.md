# Task 20261112-142642-explain-how-record-audit-write
Goal: Explain how record_audit writes an audit entry and what details are stored.
Status: ANSWERED

## Answer (no file changes were made)
record_audit is a small helper in core/authentication/utils/auth_utils.py (lines 112-115). It takes a user, an event_type string, an optional actor (another User), and an optional details string, then does a single AuthAuditLog.objects.create(user=user, actor=actor, event_type=event_type, details=details). Nothing else — no error handling, no request context; it just inserts one row into the AuthAuditLog model (core/models/authentication.py, line 124). Details stored on the entry: user — ForeignKey to the account the event is about (CASCADE delete, related_name auth_audit_logs); actor — nullable ForeignKey to the User who performed the action (SET_NULL, related_name auth_audit_actions), null when the user acted on their own account; event_type — CharField(50) restricted by choices to AUTH_AUDIT_EVENT_CHOICES (ai_action_confirmed, registration, email_verified, admin_approved, admin_rejected, account_disabled, account_reenabled, password_reset_requested, password_reset_completed); details — free-text TextField, blank by default; created_at — auto_now_add timestamp. Meta ordering is ['-created_at', '-id'], so listings come newest-first.

## Work done

## Files changed (exact state)
- none

## Verification
Not applicable: no files were changed.

## Not run / open issues
- Browser E2E, real model quality and anything not listed above as PASSED were not verified by this run.

Tokens (as reported by the provider): in 35511, out 607
