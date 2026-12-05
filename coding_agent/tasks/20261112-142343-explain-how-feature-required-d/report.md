# Task 20261112-142343-explain-how-feature-required-d
Goal: Explain how feature_required differs from plan_required in core/services/billing/decorators.py.
Status: ANSWERED

## Answer (no file changes were made)
Both decorators live in core/services/billing/decorators.py and both return a 402 JsonResponse when the user is blocked, but they gate on different things:

1. feature_required(feature_flag) — checks a boolean flag on the user's current Plan. It calls SubscriptionService.plan_allows_feature(user, feature_flag), which passes if subscription.plan.<feature_flag> is truthy (e.g. feature_required("allows_ai_workspace")). It never references a plan code or tier, so it stays correct no matter how many tiers admins define or rename; the flag is toggled per plan from the Billing Plans settings tab. The error body is {"error": "plan_upgrade_required", "required_feature": feature_flag}.

2. plan_required(plan_code) — checks the plan tier. It calls SubscriptionService.plan_allows(user, plan_code), which looks up the Plan by code and passes if the user's plan.sort_order >= that plan's sort_order (higher sort_order = higher tier). So it means "on this plan or higher". It returns False if the required plan code doesn't exist or the user has no active subscription. The error body is {"error": "plan_upgrade_required", "required_plan": plan_code}.

Shared behavior in both: superusers always pass; a missing subscription or one without access (subscription.has_access() false) blocks. The practical difference: feature_required is a per-plan boolean toggle (capability-based, tier-agnostic), while plan_required is an ordered tier threshold. The project convention (django-architecture skill) is to prefer feature_required, e.g. feature_required("allows_ai_workspace"), over plan tier checks.

## Work done

## Files changed (exact state)
- none

## Verification
Not applicable: no files were changed.

## Not run / open issues
- Browser E2E, real model quality and anything not listed above as PASSED were not verified by this run.

Tokens (as reported by the provider): in 12430, out 498
