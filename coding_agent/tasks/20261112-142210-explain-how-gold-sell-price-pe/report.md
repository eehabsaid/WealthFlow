# Task 20261112-142210-explain-how-gold-sell-price-pe
Goal: Explain how _gold_sell_price_per_gram in gold_sync_service/helpers.py chooses the price for a given purity.
Status: ANSWERED

## Answer (no file changes were made)
`_gold_sell_price_per_gram(latest_gold_price, purity_key)` (helpers.py lines 42–49) builds a dictionary mapping the four supported purity keys to the corresponding carat column on the `GoldPrice` row:

- "24k" → `latest_gold_price.carat_24k`
- "22k" → `latest_gold_price.carat_22k`
- "21k" → `latest_gold_price.carat_21k`
- "18k" → `latest_gold_price.carat_18k`

Each value is coerced to a `Decimal` via the `_to_decimal` helper (which falls back to `Decimal("0")` on any parsing error). The function then returns `price_map.get(purity_key, price_map["24k"])` — i.e. it looks up the requested `purity_key` and, if that key is not one of the four known ones, it defaults to the 24k price. In short: the caller passes an already-normalised purity key (typically produced by `_normalize_gold_purity`, which buckets any recognisable string like "22" or "916" into "22k" etc., and falls back to "24k"), and the helper simply picks the matching carat column, with 24k as the catch-all default.

## Work done

## Files changed (exact state)
- none

## Verification
Not applicable: no files were changed.

## Not run / open issues
- Browser E2E, real model quality and anything not listed above as PASSED were not verified by this run.

Tokens (as reported by the provider): in 4513, out 510
