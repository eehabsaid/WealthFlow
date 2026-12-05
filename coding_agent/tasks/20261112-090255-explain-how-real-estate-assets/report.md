# Task 20261112-090255-explain-how-real-estate-assets
Goal: Explain how real estate assets are tracked and what fixed_assets_realestate covers.
Status: ANSWERED

## Answer (no file changes were made)
Real estate assets are tracked as a base `FixedAsset` record (core/models/fixed_assets/) plus real-estate-specific one-to-one detail models, all living in the `core/models/fixed_assets_realestate/` package (split from the old 200-line `fixed_assets_realestate.py` into one-model-per-file siblings).

What `fixed_assets_realestate` covers (4 models, re-exported from `__init__.py`):

1. **RealEstateDetails** (`real_estate_details.py`) — OneToOne to FixedAsset (related_name `real_estate`). Physical/legal description of the property: country/governorate/city/district/address, lat/long, area_m2, bedrooms/bathrooms, floor/building floors, build year, elevator/garage/gas flags, private electricity/water meters, land share (ratio + sqm), facing, licensed, finishing level, furnished status (Unfurnished/Semi/Fully), description. It also stores valuation results: `last_estimated_market_price`, `last_valuation_date`, `valuation_provider` (fed by the Aqarmap property-valuation service). `to_dict()` serializes all of this for the API.

2. **AssetMortgage** (`asset_mortgage.py`) — OneToOne to FixedAsset (related_name `mortgage`). Loan amount, remaining balance, monthly installment, interest rate, start/end dates. `to_dict()` computes `net_equity = asset.current_market_value - remaining_balance`. post_save/post_delete signals call `FinancialSyncService().sync_mortgage_balance()` / `sync_deleted_mortgage_balance()` to keep projected balances in sync.

3. **AssetRental** (`asset_rental.py`) — OneToOne to FixedAsset (related_name `rental`). Monthly rent, occupancy rate, tenant name, contract start/end, payment method (Cash/Card/Bank/Bank Transfer), optional linked Bank, notes. `to_dict()` computes annual rent and rental yield (annual rent / current market value). post_save/post_delete signals call `FinancialSyncService().sync_rental_balance()` / `sync_deleted_rental_balance()` — this drives the virtual "<asset> Rental Income" line in projected balances.

4. **RentReceipt** (`rent_receipt.py`) — ForeignKey to AssetRental (related_name `receipts`), one per calendar month (unique constraint on rental + period_start). Records rent actually received (period_start, received_date, bank, currency, amount). While a receipt exists for a month, that month's virtual rental-income line is excluded from projected balances so the money is counted once as the real deposit. `apply_receipt()`/`reverse_receipt()` atomically add/subtract the amount on the matching (or auto-created) BalanceEntry, following the app-wide apply/reverse balance pattern (logic in RentReceiptService).

In short: the base FixedAsset holds identity/value; `fixed_assets_realestate` adds the property's physical details, its mortgage (liability/equity), its rental terms (income), and the month-by-month rent actually received, with signals syncing everything into the balance/projection services.

## Work done

## Files changed (exact state)
- none

## Verification
Not applicable: no files were changed.

## Not run / open issues
- Browser E2E, real model quality and anything not listed above as PASSED were not verified by this run.

Tokens (as reported by the provider): in 29727, out 938
