# Task 20261112-142428-explain-how-minor-units-in-str
Goal: Explain how minor_units in stripe_gateway.py converts an amount for currencies with different decimal places.
Status: ANSWERED

## Answer (no file changes were made)
In core/services/billing/stripe_gateway.py, `minor_units(amount, currency_code)` (lines 37–39) converts a human-readable Decimal amount into Stripe's integer minor units. It picks a factor based on the currency: if the uppercased code is in the `ZERO_DECIMAL` set (line 33 — BIF, CLP, DJF, GNF, JPY, KMF, KRW, MGA, PYG, RWF, UGX, VND, VUV, XAF, XOF, XPF, which have no subunit), the factor is 1, so the amount is unchanged (e.g. 10 JPY → 10). For every other currency the factor is 100, so the amount is multiplied by 100 (e.g. 19.99 EUR → 1999). The multiplication is done in exact Decimal arithmetic: `Decimal(str(amount)) * factor`, then `.quantize(Decimal("1"), rounding=ROUND_HALF_UP)` rounds any fractional result to the nearest integer (half away from zero), and `int(...)` returns a plain int for the API. It is used for `unit_amount` in `create_checkout` (line 102) and `amount` in `refund` (line 141). Caveat: this hardcodes two decimal tiers, so a currency needing a different exponent would not be handled, and codes are case-insensitive but a missing/unknown code defaults to the ×100 path.

## Work done

## Files changed (exact state)
- none

## Verification
Not applicable: no files were changed.

## Not run / open issues
- Browser E2E, real model quality and anything not listed above as PASSED were not verified by this run.

Tokens (as reported by the provider): in 6482, out 376
