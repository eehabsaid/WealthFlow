# Task 20261112-090146-explain-how-gold-assets-are-va
Goal: Explain how gold assets are valued and how fixed_assets_gold.py differs from the general fixed-asset flow.
Status: ANSWERED

## Answer (no file changes were made)
Gold assets are valued by weight × live market price, not by depreciation or manual entry. The model `GoldDetails` (core/models/fixed_assets_gold.py) is a OneToOne child of `FixedAsset` (related_name `gold_details`) storing gold_type, purity, weight, unit, market_price, cashback_per_gram, and purchase_weight. Its `to_dict()` normalizes the unit to grams (g/kg/oz/tola factors), computes `sell_price_per_gram = market_price / grams_per_unit`, adds `cashback_per_gram`, and yields `current_valuation = weight_in_grams * (sell_price_per_gram + cashback_per_gram)`.

The actual pricing lives in `core/services/fixed_assets/gold_sync_service/sync.py`:
- `_refresh_gold_asset_pricing(asset, details)` fetches the latest gold price (`_latest_gold_price()`). For Gulf-market owners it prices from the international spot in their own currency (`spot_gold_snapshot`); otherwise it uses the Egyptian dealer price. It sets `details.market_price = sell_price_per_gram * unit_factor`, computes `cashback_per_gram`, then sets `asset.current_market_value` (converting from the gold currency EGP to the owner's base currency via `CurrencyConversionService.convert_amount` when the base differs), plus `asset.purchase_usd_rate`/`purchase_price_usd`, `valuation_source = "Automatic"` and `last_valuation_date`.
- `_sync_gold_balance_from_assets(owner)` aggregates owned gold assets by purity into grams and upserts/deletes the owner's `BalanceEntry` rows of type GOLD (amount = grams), so net worth reflects holdings.
- `_refresh_all_gold_assets_from_live_prices()` is the system-wide pass: a live price change refreshes every owner's gold assets then re-syncs each owner's balance separately.
- `_sync_gold_details(asset, details_data)` is the create/update path (update_or_create of GoldDetails) that also triggers a pricing refresh.

How this differs from the general fixed-asset flow:
1. Gold has no depreciation or manual valuation step. General assets (e.g. real estate) go through `PropertyValuationService.refresh_asset/refresh_all`, which runs a provider pipeline (external_api / configured_market_rate), stores `last_estimated_market_price` on the real-estate details, sets `asset.current_market_value`, `valuation_source = "Automatic"`, and importantly calls `record_valuation_history(asset, ...)` to write a valuation-history row. The gold path never calls `record_valuation_history`.
2. Gold valuation is driven purely by a live external gold-price feed (weight × per-gram price + cashback), recalculated on price-change events and on save, whereas real estate uses an estimate provider that may leave the manual value unchanged when no reliable estimate exists.
3. Gold additionally maintains a mirrored GOLD `BalanceEntry` (grams by purity) tied to the user's balance/net-worth, which the generic asset flow does not create.
4. Both paths set the same asset fields (`current_market_value`, `valuation_source="Automatic"`, `last_valuation_date`), but gold also maintains USD rate fields and the per-gram price on `GoldDetails`.

No files were changed; this was read-only investigation.

## Work done

## Files changed (exact state)
- none

## Verification
Not applicable: no files were changed.

## Not run / open issues
- Browser E2E, real model quality and anything not listed above as PASSED were not verified by this run.

Tokens (as reported by the provider): in 55818, out 1415
