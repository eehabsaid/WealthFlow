# Task 20261112-142356-explain-how-subscription-has-a
Goal: Explain how Subscription.has_access and trial_days_remaining work together.
Status: COMPLETED

## Work done
- P1 Check SUBSCRIPTION_ACCESS_STATUSES definition: done - Read core/constants/billing.py via grep and core/models/billing/subscription.py. Explanation: `has_access()` (subscription.py:50-54) grants access when `status in SUBSCRIPTION_ACCESS_STATUSES` ("trialing", "active", "past_due"), except it returns False early if the status is "trialing" and `trial_end` has passed. `trial_days_remaining()` (lines 44-48) returns 0 when `trial_end` is unset, otherwise

## Files changed (exact state)
- none

## Verification
Overall: NOT VERIFIED (nothing ran)
Checks: 0 passed, 0 failed, 1 skipped, 0 not run
Automated tests: no automated test step was configured for these files
Browser E2E: NOT PERFORMED (no UI files changed, so it was not required)
- checks: SKIPPED - no files were written

## Not run / open issues
- Browser E2E, real model quality and anything not listed above as PASSED were not verified by this run.

Tokens (as reported by the provider): in 9750, out 535

## Agent's own summary (unverified claims)
- Read core/constants/billing.py via grep and core/models/billing/subscription.py. Explanation: `has_access()` (subscription.py:50-54) grants access when `status in SUBSCRIPTION_ACCESS_STATUSES` ("trialing", "active", "past_due"), except it returns False early if the status is "trialing" and `trial_end` has passed. `trial_days_remaining()` (lines 44-48) returns 0 when `trial_end` is unset, otherwise `max((trial_end - now).days, 0)`. They work together so a trial counts as access until its end date
