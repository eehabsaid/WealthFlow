# Task 20261107-174525-investigate-the-complete-fixed
Goal: Investigate the complete Fixed Assets module architecture in WealthFlow.

Trace the lifecycle of a fixed asset from creation through updates, renovations, acquisition costs, furniture, valuation, expenses, and deletion.

Cover:

1. Models and their relationships, including owner-based multi-tenancy.
2. Frontend pages, JavaScript modules, forms, modals, and API calls.
3. URL routing, views, validation, and backend service functions.
4. How asset updates synchronize related records.
5. How renovation, acquisition-cost, and furniture records generate mirrored expenses.
6. How fixed-asset operations affect balances, including which operations must use the apply/reverse pattern.
7. Signals and their side effects.
8. Permissions and ownership enforcement.
9. Relevant automated tests and their coverage.
10. Identify architectural inconsistencies, duplicated logic, missing protections, and potential data-integrity risks.

Build an end-to-end dependency map showing the sequence of calls and which components own each responsibility.

For every finding, identify exact files and functions. Distinguish confirmed implementation behavior from potential risks and assumptions.

Strictly read-only. Do not modify, create, or delete files. Do not run tests or commands. Do not propose fixes.
Status: ANSWERED

## Answer (no file changes were made)
# Fixed Assets Module — End-to-End Architecture Investigation (WealthFlow)

## 1. Models & Relationships (owner-based multi-tenancy)
Core: `core/models/fixed_assets/model.py` (`FixedAsset`, 92 lines). `owner` FK -> AUTH_USER_MODEL (null=True, related_name `fixed_assets`) is the tenancy key. Fields: name, asset_type (ASSET_TYPES), status (ASSET_STATUS, default 'Owned'), purchase_date, purchase_price, purchase_usd_rate, purchase_price_usd, current_market_value, valuation_source (VALUATION_SOURCE, default 'Manual'), last_valuation_date, notes, created_at/updated_at. `save()` (line 81) recomputes purchase_price_usd = purchase_price / purchase_usd_rate when rate>0. MRO: FixedAssetCalculationsMixin + FixedAssetSerializationMixin.
Mixins (`core/models/fixed_assets/`): calculations_mixin.py (_safe_related, _get_related_details type_map Real Estate->real_estate / Vehicles->vehicle_details / Gold->gold_details / Other Assets->other_asset_details, get_total_acquisition_costs & get_total_renovation_costs (Real-Estate-only, sum amount_base), get_total_investment, get_gain_loss, get_roi, get_appreciation, get_annual_return); serialization_mixin.py (to_dict).
Type-specific: fixed_assets_realestate/ (RealEstateDetails, AssetRental, mortgage), fixed_assets_vehicle.py, fixed_assets_gold.py, fixed_assets_other.py — synced via _sync_vehicle_details/_sync_gold_details/_sync_other_asset_details/_sync_asset_mortgage/_sync_asset_rental.
History models (`core/models/fixed_assets_history/`, one model per file, re-exported by __init__.py): renovation.py (AssetRenovation + post_save/post_delete receivers), furniture.py (AssetFurniture + receivers), acquisition_cost.py (AssetAcquisitionCost + receivers), purchase_payment.py (AssetPurchasePayment, no mirror, drives balance apply/reverse), sale.py (AssetSale + pre_save/post_save/post_delete receivers), valuation_history.py (AssetValuationHistory). Child rows inherit ownership via asset__owner.

## 2. Frontend
Vanilla-JS SPA, files under static/js/fixed_assets/ (one file per concern, <=200 lines), loaded in order from templates/partials/scripts/0N_*.html with ?v= cache-busting. Forms/modals call the api/... endpoints in section 3 via fetch.

## 3. URL routing -> Views -> Services
core/urls/fixed_assets_urls.py (99 lines) maps all routes: api/fixed-assets/ -> FixedAssetListView; api/fixed-assets/<pk>/ -> FixedAssetDetailView (GET/PUT/DELETE); api/asset-renovations/ + /categories/ + /<pk>/; api/asset-acquisition-costs/...; api/asset-furniture/...; api/asset-valuations/...; api/asset-maintenance/...; api/asset-insurance/...; api/fixed-assets/<asset_id>/sale/ -> AssetSaleView; photos; reports pdf/excel; valuation/refresh/; usd-rate/; rent-receipts.
Every view starts with _api_auth_required(request) and uses parse_json_body. Business logic in core/services/fixed_assets/: asset_purchase_service.py (_normalize_purchase_payments_payload, _apply_asset_balance_delta with select_for_update on CASH BalanceEntry raising matching_balance_entry_not_found / insufficient_balance, _apply_asset_purchase_rows_delta, _sync_asset_purchase_payments); asset_expense_mirror_service.py (domain mapping over shared core/services/shared/expense_mirror_engine.py sync_mirror/delete_mirror/get_or_create_mirror_subcategory; source types asset_renovation/asset_acquisition_cost/asset_furniture; category 'Fixed Assets'); asset_cost_sync_service.py (_sync_asset_renovations, _sync_asset_acquisition_costs); asset_maintenance_service.py (_sync_asset_furniture/insurance/maintenance/valuation_history); property_service.py, gold_sync_service.py (_sync_gold_balance_from_assets), vehicle_service.py, asset_sale_service.py, rent_receipt_service.py, property_valuation_service/ (Aqarmap/external providers), gold_valuation_service.py, usd_rate_service.py.

## 4. Asset update synchronization (PUT FixedAssetDetailView, core_views.py:45)
Inside one transaction.atomic(): (1) purchase rows — if purchase_payments present, normalize; reverse old rows (_apply_asset_purchase_rows_delta(previous_rows, sign=1)), later apply new (sign=-1) + _sync_asset_purchase_payments; if empty, delete all purchase payments. (2) sync type details (real estate/vehicle/gold/other). (3) sync child collections: furniture, renovations, acquisition_costs, maintenance, insurance, mortgage, rental, valuation_history (each _sync_asset_* creates/updates/deletes child rows -> triggers their signal receivers -> mirror sync). (4) _clear_non_selected_asset_details(asset). (5) _sync_gold_balance_from_assets(request.user). Errors: ValueError -> 400 with error_key.

## 5. Mirrored expenses (renovation/acquisition-cost/furniture)
Signal receivers in each history model file call sync_*_mirror on post_save and delete_*_mirror on post_delete (renovation.py:116-125, furniture.py:108-117, acquisition_cost.py:106-115). asset_expense_mirror_service.py maps fields -> expense_mirror_engine.sync_mirror, which update_or_create(Expense, source_type=..., source_id=...) with amount_base, category 'Fixed Assets', subcategory per source, exchange_rate=1, currency = owner base currency, and a read-only note. Mirrors do NOT touch Balance (documented) — balance stays single-sourced from the asset/child record. Zero/blank amount deletes the mirror. Contrast: renovation/acquisition/furniture CRUD VIEWS DO move balance via _apply_expense_balance_delta (renovation_views.py:75,120-131,145) — create debits, update reverses-old + re-applies-new, delete credits back. So balance is applied at the child-record view layer; the mirror is display-only.

## 6. Balance effects & apply/reverse pattern
Apply/reverse required for: asset purchase payments (PUT reverses old sign=+1, applies new sign=-1; DELETE reverses sign=+1), renovation/acquisition/furniture create/update/delete (via _apply_expense_balance_delta), asset sale (apply on save, reverse on delete — asset_sale_service.py + sale.py signals), rent receipts (rent_receipt_service.record_receipt/delete_receipt), mortgage/rental sync (property_service._reverse_rental_balance), gold asset changes (_sync_gold_balance_from_assets). Balance mutations go through BalanceEntry CASH entries with select_for_update (asset_purchase_service) or core/services/expenses/expense_balance_helpers.py::_apply_expense_balance_delta — never raw .update().

## 7. Signals & side effects
AssetRenovation/AssetFurniture/AssetAcquisitionCost: post_save -> sync Expense mirror; post_delete -> delete Expense mirror. AssetSale: pre_save (handle_asset_sale_pre_save), post_save (handle_asset_sale_save), post_delete (handle_asset_sale_delete) — apply/reverse sale balance. Re-exports exist so backup_serializer.reconnect_signals can re-bind by name. Side effects: Expense mirror rows, BalanceEntry changes, gold Balance entry.

## 8. Permissions & ownership
Every view: _api_auth_required(request) first. Reads/writes scoped: get_object_or_404(FixedAsset, pk, owner=request.user); child rows via _child_owned_object_or_404(AssetRenovation, pk, request, parent_field='asset') and list filters filter(asset__owner=request.user). No staff/superuser bypass (per security skill).

## 9. Tests (core/tests/fixed_assets/)
test_asset_acquisition_costs.py (CRUD endpoints, categories, backend calculations); test_asset_ordering_display.py (ordering of furniture/acquisition/maintenance/insurance/photos + endpoint ordering + to_dict readability); test_asset_rentals_mortgages.py (rental income balance/forecast; mortgage apply & clear-on-delete); test_asset_sales_snapshots.py (sale balance update + reverse-on-delete; certificate forecast snapshot; list snapshot); test_asset_usd_rate_fallback.py, test_usd_rate_service.py (rate math, currency neutrality); test_gold_currency_neutrality.py; test_property_valuation.py (refresh asset, history append, manual rows untouched, external provider); test_rent_receipts.py (settle-once, one-per-month, bank credit, API create/list/delete + isolation, auth); test_document_management.py (upload/list/download/replace/delete, categories/validation); test_aqarmap_diagnostics.py; test_map_tiles.py; test_photo_gallery_assets.py. E2E: tests/modules/fixed_assets.py, tests/modules/rent_receipts.py. Mirror-engine behavior covered indirectly via core/tests/balance/test_credit_card_payment.py and test_card_renewal_fee.py (shared engine apply/reverse + mirror).

## 10. Findings — inconsistencies, duplication, risks (confirmed vs assumed)
Confirmed: mirror engine is shared (expense_mirror_engine.py) and used by both Fixed Assets and Balance (credit card / card renewal fee) — good reuse. Balance apply/reverse consistently wrapped in transaction.atomic() in child CRUD views and asset PUT/DELETE. Ownership enforced at both asset and child level.
Potential risks / assumptions (not verified by running code):
1. Dual balance-ownership path for child records: renovation/acquisition/furniture balance is applied in the views (_apply_expense_balance_delta), while the asset-PUT sync path (_sync_asset_renovations etc. in asset_cost_sync_service.py) creates/deletes the same child rows and fires the mirror signals — it is not obvious from the code read whether that sync path also applies/reverses balance. If asset-PUT bulk-deletes child rows without per-row balance reverse, balance could drift. Main data-integrity risk to confirm.
2. Signal-driven mirror vs service-driven balance are two separate mechanisms that must stay in lockstep; a bulk delete() of an asset cascades child rows firing post_delete mirror deletions, but balance reversal on asset DELETE only happens for AssetPurchasePayment rows (core_views.py:160-162) — child renovation/furniture/acquisition balance rows are NOT explicitly reversed on asset DELETE. Likely gap (assumed, not confirmed): deleting an asset may orphan already-debited balance.
3. _sync_mirror stores exchange_rate=1 and base-currency amount only — mirrors lose the original currency of the child record (child has usd_rate/amount_usd but mirror only amount_base). Display-only fidelity limitation.
4. normalize_date defensive parsing (expense_mirror_engine.py:34) signals some CRUD paths assign raw strings to DateFields — latent type-safety smell.
5. FixedAsset.owner is null=True — an asset without an owner would bypass owner=request.user filters (no DB constraint prevents such rows).
6. Duplicated error-mapping: _balance_error_response copy-pasted across renovation/acquisition/furniture views (same dict) — duplication.
7. 200-line rule: files comply; fixed_asset_core_views.py is 176 lines (OK).
8. get_roi and get_appreciation are identical (calculations_mixin.py:49-59) — redundant/duplicated logic.
Not checked: did not run the test suite, did not open every frontend JS file, and did not execute code to confirm runtime behavior of the asset-DELETE balance-reversal gap (finding 2) or the asset-PUT child-sync balance path (finding 1); those are flagged as assumptions to verify.

## Dependency map (call sequence)
Frontend (static/js/fixed_assets/*) -> fetch -> core/urls/fixed_assets_urls.py -> core/views/fixed_assets/*_views.py [_api_auth_required, parse_json_body] -> (a) FixedAssetDetailView.put -> transaction.atomic: asset_purchase_service normalize/_apply_asset_purchase_rows_delta (Balance CASH apply/reverse); vehicle/gold/other/property _sync_* (type details, gold Balance); asset_maintenance_service _sync_asset_furniture/insurance/maintenance/valuation_history; asset_cost_sync_service _sync_asset_renovations/_sync_asset_acquisition_costs -> child .save()/.delete() -> fixed_assets_history/* post_save/post_delete receivers -> asset_expense_mirror_service sync_*_mirror/delete_*_mirror -> shared/expense_mirror_engine sync_mirror/delete_mirror -> Expense (read-only mirror); gold_sync_service _sync_gold_balance_from_assets (gold Balance entry). (b) AssetRenovation/Furniture/Acquisition List/Detail views -> _apply_expense_balance_delta (expenses/expense_balance_helpers) -> BalanceEntry apply/reverse + same mirror signals. (c) AssetSaleView -> asset_sale_service + sale.py signals (apply/reverse). (d) RentReceipt views -> rent_receipt_service.record_receipt/delete_receipt (Balance). (e) Valuation refresh -> property_valuation_service -> AssetValuationHistory + current_market_value.
Ownership of responsibilities: Models = schema + signal registration; fixed_assets_history/* = signal receivers; asset_expense_mirror_service + expense_mirror_engine = Expense mirror; asset_purchase_service + expense_balance_helpers = Balance apply/reverse; views = auth + orchestration + error mapping; core/urls/fixed_assets_urls.py = routing.

## Work done

## Files changed (exact state)
- none

## Verification
Not applicable: no files were changed.

## Not run / open issues
- Browser E2E, real model quality and anything not listed above as PASSED were not verified by this run.

Tokens (as reported by the provider): in 314052, out 7882
