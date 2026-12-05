# Task 20261112-142328-explain-how-the-subscription-r
Goal: Explain how the subscription_required decorator decides to block a request.
Status: ANSWERED

## Answer (no file changes were made)
The subscription gate lives in `core/middleware/subscription_required.py` (`SubscriptionRequiredMiddleware`). For each request it blocks only when ALL of these hold: (1) `request.path` starts with `/api/`; (2) `request.user.is_authenticated` (anonymous users fall through to the view's own auth handling); (3) the request is not exempt — `_exempt()` returns True for any path under `/api/auth/`, `/api/billing/`, or `/api/account/`, and for GET/HEAD on `/api/settings/` (shell language/theme prefs); (4) `SubscriptionService.is_lapsed(user)` is True. When all four pass, it short-circuits the middleware chain and returns HTTP 402 `{"error": "subscription_required", "message": "Your trial or subscription has ended."}`; otherwise it calls `get_response(request)` untouched.

`is_lapsed` (in `core/services/billing/subscription_service.py`) returns False for: anonymous users, superusers, users with no `Subscription` row (sysadmin-created accounts aren't billed; self-registered users always get a trial row), and users whose subscription `has_access()` is still true. It returns True only when the user has a subscription row that no longer grants access (expired trial, canceled, unpaid) AND the user's `UserProfile.is_sysadmin` is not set — so sysadmins are never blocked. Relatedly, `has_active_access` auto-flips a trialing subscription past its `trial_end` to `status="expired"` and denies access, which is what eventually makes `is_lapsed` true for that user.

Net effect: a lapsed, non-admin user gets 402 on every `/api/` data endpoint, but can still authenticate, view/change their billing status, export/delete account data, and load the shell settings — everything needed to see the "Your trial has ended" banner and upgrade. Non-`/api/` routes (SPA shell, auth/legal pages, Paymob return) are untouched by the middleware.

## Work done

## Files changed (exact state)
- none

## Verification
Not applicable: no files were changed.

## Not run / open issues
- Browser E2E, real model quality and anything not listed above as PASSED were not verified by this run.

Tokens (as reported by the provider): in 8662, out 624
