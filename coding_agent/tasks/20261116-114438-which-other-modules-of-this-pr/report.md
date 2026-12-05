# Task 20261116-114438-which-other-modules-of-this-pr
Goal: Which other modules of this project does `core/reports/balance_report_view.py` import from, and what does it use each one for? Answer only; do not plan or change anything.
Status: ANSWERED

## Answer (no file changes were made)
core/reports/balance_report_view.py (78 lines) imports from these other project modules:

1. **core.models** (line 4) — `BalanceEntry` and `Bank`. Used to query the user's balance entries (`BalanceEntry.objects.select_related("bank", "currency").filter(owner=request.user)`) and their bank accounts (`Bank.objects.filter(owner=request.user)`), then group entries by bank and separate unbanked (cash/home) entries.

2. **core.services.balance.net_worth_service** (line 5) — `NetWorthService`. Used to compute portfolio components via `NetWorthService(request.user).portfolio_components()`; the response includes `certificate_total_base`, `certificate_interest_total_base`, `fixed_assets_total_base`, and `net_worth_base` from that data.

3. **core.services.shared.base_currency** (line 6) — `get_user_base_code`. Used to resolve the user's base currency code (`base_code = get_user_base_code(request.user)`).

4. **core.services.shared.currency_conversion_service** (line 7) — `CurrencyConversionService`. Used to fetch exchange rates to the base currency (`CurrencyConversionService.get_rates_to_base(base_code)`) and convert each bank entry's amount to the base currency when summing per-bank totals.

5. **core.validators** (line 8) — `_api_auth_required`. Used at the start of the `get` handler to reject unauthenticated requests before any processing.

6. **core.views.certificate_views** (line 11, optional try/except import) — `_run_certificate_interest_sync`. Called once per request (`_run_certificate_interest_sync()`) to sync certificate interest before building the report; a no-op stub is defined as a fallback if the import fails.

(Django's own `django.views.View` and `django.http.JsonResponse` are also imported but are framework, not project modules.)

## Work done

## Files changed (exact state)
- none

## Verification
Not applicable: no files were changed.

## Not run / open issues
- Browser E2E, real model quality and anything not listed above as PASSED were not verified by this run.

Tokens (as reported by the provider): in 5751, out 463
