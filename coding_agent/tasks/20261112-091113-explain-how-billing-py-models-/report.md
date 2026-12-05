# Task 20261112-091113-explain-how-billing-py-models-
Goal: Explain how billing.py models a subscription or plan.
Status: ANSWERED

## Answer (no file changes were made)
billing.py's package models a subscription as two linked models: (1) `Plan` (core/models/billing/plan.py) — a purchasable tier with a unique `code` slug, `name`, `billing_interval_days` (default 30), `is_active`, `sort_order`, and a feature-gating flag `allows_ai_workspace` (a plain boolean per feature, deliberately not tied to a hardcoded 'pro' code). Prices are not stored on the plan itself: `price_for(currency_code)` looks up a related `PlanPrice` row (one per app-configured Currency) and returns its amount or None. (2) `Subscription` (core/models/billing/subscription.py) — one record per user via `owner` OneToOne to AUTH_USER_MODEL (using the app's `owner` multi-tenancy convention), pointing at a `Plan` with `on_delete=PROTECT`. It tracks lifecycle: `status` (choices from SUBSCRIPTION_STATUS_CHOICES, default 'trialing'), `trial_end`, `current_period_end`, `canceled_at`, plus payment gateway fields (`gateway`, `gateway_customer_id`, `gateway_subscription_id`). Helper methods implement access logic: `is_trialing()`, `trial_days_remaining()`, and `has_access()` — which denies access when a trialing subscription's `trial_end` has passed, otherwise allows it if the status is in SUBSCRIPTION_ACCESS_STATUSES. `to_dict()` serializes the plan, status, trial info, period end, gateway, and computed `has_access` for the API.

## Work done

## Files changed (exact state)
- none

## Verification
Not applicable: no files were changed.

## Not run / open issues
- Browser E2E, real model quality and anything not listed above as PASSED were not verified by this run.

Tokens (as reported by the provider): in 9046, out 455
