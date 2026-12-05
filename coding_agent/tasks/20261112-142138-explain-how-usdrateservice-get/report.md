# Task 20261112-142138-explain-how-usdrateservice-get
Goal: Explain how UsdRateService.get_rate_for_currency picks the rate and when it raises UsdRateError.
Status: ANSWERED

## Answer (no file changes were made)
UsdRateService.get_rate_for_currency(currency_id) returns a UsdRateResult whose rate is always "units of the purchase currency per 1 USD" (so converting to USD is always amount / rate).

Steps:
1. Look up the Currency by pk. If it's USD, it immediately returns rate=1.0 (no lookup, no error).
2. Otherwise it builds a dict of the latest exchange-rate rows keyed by currency code via _latest_rate_by_code() (which uses core.services.shared.latest_rates.latest_exchange_rates()).
3. It reads usd_buy_rate = the buy_rate for the "USD" row. If that row is missing/zero, it raises UsdRateError("Error loading exchange rates.").
4. If the currency code equals the pivot code (get_rate_pivot_code()) or the currency wasn't found at all, it returns usd_buy_rate rounded to 5 decimals — because the table is pivoted through that code and stores "pivot per 1 USD", which is already the target convention.
5. For any other currency it reads currency_buy_rate (buy_rate for that currency). If missing/zero it again raises UsdRateError("Error loading exchange rates."). Otherwise it computes rate = usd_buy_rate / currency_buy_rate (i.e. (pivot/USD) / (pivot/currency) = currency per USD) and returns it rounded to 5 decimals.

So UsdRateError is raised only in two cases: the USD reference row is absent in the latest rates, or (for a non-pivot, non-USD currency) that currency's row is absent. A missing Currency row does not raise — it falls back to the pivot-code path. Note _get_buy_rate returns 0.0 for a missing row, so a genuinely zero buy_rate would also trigger the same error.

## Work done

## Files changed (exact state)
- none

## Verification
Not applicable: no files were changed.

## Not run / open issues
- Browser E2E, real model quality and anything not listed above as PASSED were not verified by this run.

Tokens (as reported by the provider): in 4151, out 447
