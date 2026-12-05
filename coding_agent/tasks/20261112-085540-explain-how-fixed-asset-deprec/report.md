# Task 20261112-085540-explain-how-fixed-asset-deprec
Goal: Explain how fixed-asset depreciation is calculated and where it's stored
Status: ANSWERED

## Answer (no file changes were made)
Investigation result: this codebase does NOT implement accounting-style fixed-asset depreciation.

What exists instead:
1. The FixedAsset model (core/models/fixed_assets/model.py) stores purchase_price, current_market_value, purchase_date, valuation_source, last_valuation_date — no useful_life, depreciation_method, or accumulated_depreciation fields.
2. Derived metrics live in core/models/fixed_assets/calculations_mixin.py (FixedAssetCalculationsMixin): get_total_investment() = purchase_price + acquisition costs + renovation costs; get_gain_loss() = current_market_value − total investment; get_roi()/get_appreciation() = gain_loss / investment × 100; get_annual_return() = (current_market_value/investment)^(1/holding_years) − 1, with holding_years = (today − purchase_date).days / 365.25. These measure market appreciation/ROI, not depreciation.
3. 'Depreciation' only appears in documentation/AI-knowledge text (ai/knowledge/MANIFEST.json, ai/doc_engine/content/page_descriptions.json, Modelfile_* knowledge files) describing analytics over valuation/appreciation/depreciation — no code computes a depreciation charge.
4. Storage: all values are Decimal fields on the FixedAsset row itself (core/models/fixed_assets/model.py); cost items are mirrored Expense rows (source_type set, read-only) per the fixed-assets skill. There is no depreciation table or column.

So: there is no depreciation calculation to explain beyond the inverse — the app tracks asset value changes via current_market_value vs. total investment (gain/loss, ROI, annualized return) computed on the fly in calculations_mixin.py and stored as the current_market_value field on FixedAsset.

## Work done

## Files changed (exact state)
- none

## Verification
Not applicable: no files were changed.

## Not run / open issues
- Browser E2E, real model quality and anything not listed above as PASSED were not verified by this run.

Tokens (as reported by the provider): in 67529, out 1272
