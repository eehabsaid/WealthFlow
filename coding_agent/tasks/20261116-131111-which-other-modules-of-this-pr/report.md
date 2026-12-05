# Task 20261116-131111-which-other-modules-of-this-pr
Goal: Which other modules of this project does `core/views/balance/currency_exchange_crud_views.py` import from, and what does it use each one for? Answer only; do not plan or change anything.
Status: ANSWERED

## Answer (no file changes were made)
This file imports from four project modules (plus Django/stdlib, which are not project modules):

1. `core.services.shared.base_currency` — imports `get_user_base_code`. Used as a fallback currency code when a BalanceEntry has no explicit currency set (lines 75-76 and 131-132).

2. `core.validators` — imports `_api_auth_required`. Called at the top of every handler (GET, POST, PUT, DELETE) to enforce API authentication before any logic runs (lines 16, 51, 106, 163).

3. `core.validators.json_body` — imports `parse_json_body`. Used to parse the JSON request body in the POST (line 55) and PUT (line 114) handlers.

4. `core.models` — imports `CurrencyExchange` and `BalanceEntry`. `CurrencyExchange` is the primary model being listed, created, updated, and reversed. `BalanceEntry` is used to look up the source and destination balances and verify ownership (lines 68-69, 127-128).

5. `core.services.shared.currency_conversion_service` — imports `CurrencyConversionService`. Calls `CurrencyConversionService.convert_amount(...)` to convert the from-amount to the to-amount using an optional custom rate (lines 78-80, 134-136).

## Work done

## Files changed (exact state)
- none

## Verification
Not applicable: no files were changed.

## Not run / open issues
- Browser E2E, real model quality and anything not listed above as PASSED were not verified by this run.

Tokens (as reported by the provider): in 10504, out 850
