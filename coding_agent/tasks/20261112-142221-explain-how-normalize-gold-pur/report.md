# Task 20261112-142221-explain-how-normalize-gold-pur
Goal: Explain how _normalize_gold_purity in gold_sync_service/helpers.py maps user input to a purity key.
Status: ANSWERED

## Answer (no file changes were made)
_normalize_gold_purity(purity_value) (core/services/fixed_assets/gold_sync_service/helpers.py, lines 29–39) converts arbitrary user input into one of the four purity keys "24k", "22k", "21k", "18k". It first coerces the input to a lowercased, stripped string (None becomes ""). Then it does substring matching in priority order: if the text contains "24" or the fineness "999" it returns "24k"; else "22" or "916" → "22k"; else "21" or "875" → "21k"; else "18" or "750" → "18k". Anything that matches none of these (including empty/None input) falls back to "24k". So carat labels ("22k", "22 karat") and fineness codes ("916", "916.5") are all recognised, and the key is then used to pick the matching carat column (e.g. in _gold_sell_price_per_gram) or a GoldPuritySetting row.

## Work done

## Files changed (exact state)
- none

## Verification
Not applicable: no files were changed.

## Not run / open issues
- Browser E2E, real model quality and anything not listed above as PASSED were not verified by this run.

Tokens (as reported by the provider): in 12227, out 414
