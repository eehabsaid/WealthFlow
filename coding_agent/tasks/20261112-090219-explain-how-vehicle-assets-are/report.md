# Task 20261112-090219-explain-how-vehicle-assets-are
Goal: Explain how vehicle assets are modeled and whether depreciation is applied.
Status: ANSWERED

## Answer (no file changes were made)
Vehicle assets are modeled as a subtype of the generic FixedAsset model, following the same pattern as real estate, gold, and other assets:

1. Base model — `core/models/fixed_assets/model.py` defines `FixedAsset` with the common financial fields (purchase_price, purchase_date, current_market_value, valuation_source, last_valuation_date, asset_type). A vehicle is a FixedAsset row with asset_type = "Vehicles".

2. Type-specific details — `core/models/fixed_assets_vehicle.py` defines `VehicleDetails`, a OneToOneField child of FixedAsset (related_name="vehicle_details") holding brand, model, year, vin, engine, transmission, fuel_type, mileage, plate_number, license_expiry_date, and color. It also defines two per-asset history models:
   - `AssetMaintenance` (FK to FixedAsset, related_name="maintenance"): date, maintenance_type, cost, notes.
   - `AssetInsurance` (FK to FixedAsset, related_name="insurance"): company, policy_number, expiry_date, premium.

3. Lookups/serialization — `core/models/fixed_assets/calculations_mixin.py` maps "Vehicles" -> "vehicle_details" in `_get_related_details()`, and `serialization_mixin.py` includes `vehicle_details.to_dict()` in the asset's dict output.

Depreciation: NO depreciation is applied to vehicles (or any asset type). The codebase contains no useful_life, depreciation_method, or depreciation-schedule fields, and no depreciation calculation anywhere in the models or services. "Depreciation" appears only in documentation/AI-knowledge text. Instead, value change is tracked by comparing `current_market_value` against total investment (purchase_price + acquisition/renovation costs, the latter two being Real-Estate-only), with derived metrics in `FixedAssetCalculationsMixin`: get_gain_loss(), get_roi(), get_appreciation(), and get_annual_return(). Maintenance and insurance costs are stored as history rows on the vehicle, not as adjustments to asset value. So a vehicle's "depreciation" is implicitly reflected only in whatever market value the user records via current_market_value — there is no automatic or formula-based depreciation.

## Work done

## Files changed (exact state)
- none

## Verification
Not applicable: no files were changed.

## Not run / open issues
- Browser E2E, real model quality and anything not listed above as PASSED were not verified by this run.

Tokens (as reported by the provider): in 17796, out 781
