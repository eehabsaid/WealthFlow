# Task 20261112-104401-explain-how-planprice-is-chose
Goal: Explain how PlanPrice is chosen for a user's billing currency if their currency has no configured price.
Status: ANSWERED

## Answer (no file changes were made)
There is no fallback: a plan price is chosen only by an exact currency match, and a currency with no configured PlanPrice simply has no purchasable price.

How it works:
- Prices are stored as one `PlanPrice` row per app-configured `Currency` (`core/models/billing/plan_price.py`); the plan itself (`core/models/billing/plan.py`) carries no amount. `Plan.price_for(currency_code)` (plan.py:26-28) does `self.prices.filter(currency__code=currency_code).first()` and returns `None` when there is no row — no default, no conversion, no USD fallback.
- The plans API (`/api/billing/plans/`, `billing_plans` in `core/views/billing_views.py:73`) returns every price row via `Plan.to_dict()`. The only view-side adjustment is `_hide_egp_prices` (billing_views.py:22-46): gulf-market users (no EGP anywhere in their account) have EGP rows filtered out; all other rows are unchanged.
- The frontend picks the user's price by matching their base currency code against that list: `static/js/billing/plans_page.js:82` does `(plan.prices || []).find((p) => p.currency_code === _plansPageCurrency)` and, when the match is missing, renders the "No prices set" hint (plans_page.js:89). The same pattern is in `static/js/settings/billing/render.js:8-11`.
- Checkout enforces it: `CheckoutService._create_pending_invoice` (`core/services/billing/checkout_service.py:30-33`) calls `plan.price_for(currency.code)` and raises `CheckoutError("This plan has no price set in the selected currency.")` if it is `None`. `select_gateway(currency.code)` (checkout_service.py:59-64) can additionally refuse a currency no configured gateway can charge.

So if a user's currency has no PlanPrice, the plan page shows "No prices set" for that plan and checkout is blocked with the explicit error — the user must pick a currency that does have a price (e.g. EGP or USD).

## Work done

## Files changed (exact state)
- none

## Verification
Not applicable: no files were changed.

## Not run / open issues
- Browser E2E, real model quality and anything not listed above as PASSED were not verified by this run.

Tokens (as reported by the provider): in 72912, out 1111
