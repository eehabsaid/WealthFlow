# Task 20261112-090339-explain-how-deleting-a-fixed-a
Goal: Explain how deleting a fixed asset affects its mirrored expense entries.
Status: ANSWERED

## Answer (no file changes were made)
Deleting a fixed asset removes its mirrored Expense rows automatically, via a cascade chain — no manual expense cleanup needed. Here's how it works (confirmed by reading the code):

1. Cascade from the asset. Each history record points at the asset with `on_delete=models.CASCADE`: `AssetRenovation.asset` (core/models/fixed_assets_history/renovation.py:23-27), and likewise `AssetAcquisitionCost` and `AssetFurniture`. So when the FixedAsset is deleted, Django deletes all of its renovation/acquisition-cost/furniture rows in the same transaction.

2. post_delete signal fires on each child row. Each history model has a `post_delete` receiver: renovation.py:122-125 `handle_asset_renovation_delete` calls `delete_renovation_mirror(instance.id)` (same pattern in acquisition_cost.py and furniture.py).

3. The mirror row is deleted. `delete_renovation_mirror` → `delete_mirror(SOURCE_RENOVATION, renovation_id)` in core/services/fixed_assets/asset_expense_mirror_service.py:92-93 → core/services/shared/expense_mirror_engine.py:66-69, which simply runs `Expense.objects.filter(source_type=source_type, source_id=source_id).delete()`.

Key mechanics behind the mirror:
- Each mirror Expense row is uniquely identified by `(source_type, source_id)` — e.g. source_type `asset_renovation` + the renovation's id (expense_mirror_engine.py:105-109). That's how the engine finds exactly the right Expense row to delete.
- Mirrors are read-only: rows with `source_type` set cannot be edited or deleted directly through ExpenseService (error `readonly_mirrored_expense`); the notes on each mirror even say "edit/delete it from the Fixed Assets tab instead" (asset_expense_mirror_service.py:78,101,124).
- The mirror is spend-only: it accumulates the amount in Expenses/dashboards but never touches the balance, which stays single-sourced from the asset record (asset_expense_mirror_service.py:2-5).
- Deleting one mirror does NOT delete the shared "Fixed Assets" category/subcategory rows — only the Expense row itself is removed.

One nuance worth knowing: `sync_mirror` also self-deletes the mirror when the source amount is zero/blank (expense_mirror_engine.py:81-84), so a zero-amount renovation never leaves a $0 expense row.

I did not run the test suite; this is a read-only trace of the code paths.

## Work done

## Files changed (exact state)
- none

## Verification
Not applicable: no files were changed.

## Not run / open issues
- Browser E2E, real model quality and anything not listed above as PASSED were not verified by this run.

Tokens (as reported by the provider): in 56899, out 1164
