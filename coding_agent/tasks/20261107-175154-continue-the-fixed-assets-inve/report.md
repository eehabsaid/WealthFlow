# Task 20261107-175154-continue-the-fixed-assets-inve
Goal: Continue the Fixed Assets investigation. Focus exclusively on the two potential balance-integrity issues identified in your previous response.

ISSUE 1 — Fixed Asset deletion:
Trace FixedAssetDetailView.delete completely, including transaction boundaries, purchase-payment reversal, child-record deletion, Django cascade behavior, and all post_delete signals.

Determine whether deleting an asset correctly reverses the balance effects of:
- Purchase payments
- Renovations
- Acquisition costs
- Furniture

ISSUE 2 — Fixed Asset update synchronization:
Trace the exact implementations of:
- _sync_asset_renovations
- _sync_asset_acquisition_costs
- _sync_asset_furniture

Determine whether creating, updating, or deleting child records through the parent FixedAsset PUT endpoint applies or reverses their associated balance changes.

Compare these paths with the individual child CRUD endpoints.

For both issues:
1. Identify every function involved and its exact file and line range.
2. Follow the actual call sequence, including signals.
3. Check transaction.atomic boundaries.
4. Determine whether BalanceEntry is changed, and by how much, in each operation.
5. Provide concrete numerical examples of any confirmed discrepancy.
6. Identify existing tests that cover or fail to cover the behavior.

Classify each issue as confirmed defect, correct behavior, or unresolved risk.

Strictly read-only. Do not modify, create, or delete files. Do not run tests or commands. Do not propose fixes.
Status: ANSWERED

## Answer (no file changes were made)
## ISSUE 1 — Fixed Asset deletion: CONFIRMED DEFECT

### Call sequence
`FixedAssetDetailView.delete` — core/views/fixed_assets/fixed_asset_core_views.py:148-175
1. auth + load asset (149-152)
2. Build purchase_rows from AssetPurchasePayment (154-156)
3. `with transaction.atomic():` (159)
   - if purchase_rows: `_apply_asset_purchase_rows_delta(purchase_rows, sign=1)` (161-162) → asset_purchase_service.py:136-145 → `_apply_asset_balance_delta(amount_delta=+amount)` → REVERSES purchase-payment balance (money returned to Cash/bank). Correct.
   - `asset.delete()` (164)
   - `_sync_gold_balance_from_assets` (165)

### Cascade + signals (what asset.delete() triggers)
- AssetRenovation.asset on_delete=CASCADE (renovation.py:23-27)
- AssetFurniture.asset on_delete=CASCADE (furniture.py:23-27)
- AssetAcquisitionCost.asset on_delete=CASCADE (acquisition_cost.py)
- Each post_delete signal only deletes the read-only Expense MIRROR:
  - renovation.py:122-125 → delete_renovation_mirror
  - furniture.py:114-117 → delete_furniture_mirror
  - acquisition_cost.py:112-114 → delete_acquisition_cost_mirror
  - delete_mirror (expense_mirror_engine.py:66-69) = Expense.objects.filter(...).delete() — does NOT touch BalanceEntry (mirrors are balance-free by design, asset_expense_mirror_service.py:4-6).

### The defect
When these child rows were created (PUT sync or child CRUD), `_apply_expense_balance_delta(payment_method, bank_id, -amount)` debited the Cash/bank BalanceEntry. On asset deletion, NO code re-applies `+amount` for renovations, acquisition costs, or furniture — the delete view only reverses purchase payments. The cascade fires only mirror-deletion signals, which leave the BalanceEntry untouched.

### Concrete numerical example
Real-estate asset with: purchase payment 100,000 Cash; renovation 20,000 Cash; acquisition cost 5,000 Cash; furniture 10,000 Cash. Cash BalanceEntry starts 135,000 → after creation = 0.
DELETE asset: purchase payment reversed +100,000 (correct); renovation/acquisition/furniture NOT reversed (defect). Final Cash BalanceEntry = 100,000, should be 135,000 → 35,000 permanently lost / double-spent.

### Test coverage
No test covers asset-deletion balance reversal for the three child record types. Existing balance tests cover only acquisition-cost single-row delete (core/tests/fixed_assets/test_asset_acquisition_costs.py:90), rentals/mortgages (test_asset_rentals_mortgages.py), and asset sales (test_asset_sales_snapshots.py:32). GAP: no test asserts BalanceEntry is restored when a parent FixedAsset is deleted while it has renovations/acquisition costs/furniture.

## ISSUE 2 — Fixed Asset update synchronization: CORRECT BEHAVIOR

All three sync functions apply the reverse-old / apply-new pattern and match the child CRUD endpoints.

- `_sync_asset_renovations` — asset_cost_sync_service.py:9-60: existing row reverse `+row.amount_base` (28), update, apply new `-amount_base` (54); new row apply `-amount_base` (54); removed row reverse `+old.amount_base` (59) then delete (60). Within caller's transaction.atomic() (fixed_asset_core_views.py:78).
- `_sync_asset_acquisition_costs` — asset_cost_sync_service.py:63-109: reverse old (79), apply new (103), reverse removed (108). Same pattern.
- `_sync_asset_furniture` — asset_maintenance_service.py:50-103: reverse old (71), apply new (97), reverse removed (102). Same pattern.

### Comparison with child CRUD endpoints
- AssetFurnitureDetailView.put (fixed_asset_furniture_views.py:88-135): reverse `+old_amount_base` (120-125), apply `-amount_base` (126-131) — SAME net effect.
- AssetFurnitureDetailView.delete (137-155): reverse `+amount_base` (145-150) then delete — SAME as sync removed-row branch.
- AssetFurnitureListView.post (49-84): apply `-amount_base` — SAME as sync new-row branch.
Renovation/acquisition detail views follow the same pattern. No discrepancy between parent-PUT sync and individual child CRUD.

### Numerical check (furniture PUT, 10,000 → 15,000)
Reverse +10,000, apply −15,000 → net −5,000 (correct). Child PUT endpoint produces identical net −5,000.

### Classification
- Issue 1 (deletion): CONFIRMED DEFECT — renovation/acquisition-cost/furniture balance effects are not reversed on asset delete; only purchase payments are.
- Issue 2 (update sync): CORRECT BEHAVIOR — sync functions properly apply/reverse balance deltas and are consistent with child CRUD endpoints.

Read-only investigation; nothing modified, no tests run. Numerical examples are derived from tracing the code, not from a live run.

## Work done

## Files changed (exact state)
- none

## Verification
Not applicable: no files were changed.

## Not run / open issues
- Browser E2E, real model quality and anything not listed above as PASSED were not verified by this run.

Tokens (as reported by the provider): in 344175, out 5857
