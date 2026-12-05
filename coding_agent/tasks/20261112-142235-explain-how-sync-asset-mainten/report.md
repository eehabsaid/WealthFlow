# Task 20261112-142235-explain-how-sync-asset-mainten
Goal: Explain how _sync_asset_maintenance in asset_maintenance_service.py decides which rows to create, update or delete.
Status: ANSWERED

## Answer (no file changes were made)
_sync_asset_maintenance (lines 18-32 of core/services/fixed_assets/asset_maintenance_service.py) uses a delete-then-recreate strategy with no update path.  

1. **Delete**: It unconditionally deletes every existing AssetMaintenance row for the asset: `AssetMaintenance.objects.filter(asset=asset).delete()`.  
2. **Type gate**: If `asset.asset_type` is not in `VEHICLE_ASSET_TYPES`, it returns immediately — so non-vehicle assets always end up with zero maintenance rows.  
3. **Recreate**: For vehicles, it iterates the incoming `items` list, skips any item that has no `date`, and creates a fresh `AssetMaintenance` row for each valid item with `date`, `maintenance_type` (default ""), `cost` (default 0), and `notes` (default "").  

So: any row not represented in the new `items` list is deleted, items without a date are silently skipped, and every surviving item gets a brand-new row with a new id. There is no matching by id and no update — this is in deliberate contrast to `_sync_asset_furniture` (lines 50-103), which updates-or-creates by id to keep furniture row ids stable for the `AssetRenovation.furniture` SET_NULL FK.

## Work done

## Files changed (exact state)
- none

## Verification
Not applicable: no files were changed.

## Not run / open issues
- Browser E2E, real model quality and anything not listed above as PASSED were not verified by this run.

Tokens (as reported by the provider): in 13676, out 912
