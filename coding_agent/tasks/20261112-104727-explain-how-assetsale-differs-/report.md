# Task 20261112-104727-explain-how-assetsale-differs-
Goal: Explain how AssetSale differs from the other fixed_assets_history models in how it's related to FixedAsset.
Status: COMPLETED

## Work done
- P1 Read AssetSale model + 1 more: done - AssetSale relates to FixedAsset via OneToOneField (related_name='sale'), while all other fixed_assets_history models (AssetAcquisitionCost, AssetFurniture, AssetPurchasePayment, AssetRenovation, AssetValuationHistory) use ForeignKey. So a FixedAsset can have at most one AssetSale but unlimited records of each other type. I only read the six model files; I did not check migrations, API behavior, or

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

Tokens (as reported by the provider): in 56459, out 1277

## Agent's own summary (unverified claims)
- AssetSale relates to FixedAsset via OneToOneField (related_name='sale'), while all other fixed_assets_history models (AssetAcquisitionCost, AssetFurniture, AssetPurchasePayment, AssetRenovation, AssetValuationHistory) use ForeignKey. So a FixedAsset can have at most one AssetSale but unlimited records of each other type. I only read the six model files; I did not check migrations, API behavior, or enforcement code.
