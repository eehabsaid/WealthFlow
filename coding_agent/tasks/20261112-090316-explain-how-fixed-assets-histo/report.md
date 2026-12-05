# Task 20261112-090316-explain-how-fixed-assets-histo
Goal: Explain how fixed_assets_history records changes to an asset over time.
Status: ANSWERED

## Answer (no file changes were made)
fixed_assets_history is a package (core/models/fixed_assets_history/) of one model per file, each a child of FixedAsset via a ForeignKey (AssetSale uses OneToOne), that together form an append/linked history of what happened to an asset over time:

1. AssetPurchasePayment (purchase_payment.py) – one row per payment made when the asset was bought: currency, payment_method, bank, amount. Ordered by id, so it records the purchase price as a series of payments.

2. AssetRenovation (renovation.py) – renovation/improvement events: date, category, description, amount_base with usd_rate/amount_usd, payment_method, bank, optional link to a piece of AssetFurniture. post_save/post_delete receivers call asset_expense_mirror_service.sync_renovation_mirror / delete_renovation_mirror, so each renovation also maintains a read-only mirrored Expense row (edit the source record, never the mirror).

3. AssetFurniture (furniture.py) – furniture items attached to an asset, themselves mirrorable to Expense rows via the same mirror service.

4. AssetAcquisitionCost (acquisition_cost.py) – acquisition-related costs, also creating mirrored Expense rows.

5. AssetValuationHistory (valuation_history.py) – an append-only valuation log: valuation_date, market_value, valuation_source (default "Manual", choices from FixedAsset.VALUATION_SOURCE), notes, created_at; ordered by -valuation_date so the latest valuation is first. This is the direct "value over time" record (fed e.g. by manual entries, Aqarmap property valuation, gold price sync).

6. AssetSale (sale.py) – terminal event: OneToOne to the asset, sale_date, sale_price, selling_expenses, net_sale_amount, plus deposit details (BalanceEntry, currency, method, bank). Its signal receivers keep balances in sync: pre_save snapshots the previous deposit_balance_id and net_sale_amount; post_save calls FinancialSyncService().sync_asset_sale_balance; post_delete calls sync_deleted_asset_sale_balance, so updating or removing a sale reverses/re-applies the balance entry.

Conventions: all FKs use on_delete=CASCADE (asset deletion removes its history), each file carries its own tightly-coupled signal receivers, re-exports live in the package __init__.py, and to_dict() on each model is what views serialize. In short, the package records an asset's life-cycle — purchase payments, acquisition costs, furniture, renovations, valuation snapshots, and the eventual sale — with signals propagating the financial side-effects (Expense mirrors, BalanceEntries) rather than storing them in the asset row itself.

## Work done

## Files changed (exact state)
- none

## Verification
Not applicable: no files were changed.

## Not run / open issues
- Browser E2E, real model quality and anything not listed above as PASSED were not verified by this run.

Tokens (as reported by the provider): in 28129, out 852
