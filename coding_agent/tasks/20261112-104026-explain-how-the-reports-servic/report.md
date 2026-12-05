# Task 20261112-104026-explain-how-the-reports-servic
Goal: Explain how the reports service picks which currency to use when a user has balances in multiple currencies.
Status: ANSWERED

## Answer (no file changes were made)
The reports service never derives a currency from the user's balances — it always reports in the user's single configured base currency, and every balance/expense in any other currency is converted to it.

How it works:
1. Entry point sets the context. Each top-level report generator (e.g. `core/reports/generate_report_generator/core.py:42`, `core/reports/fixed_asset_report_helpers/context.py:42`) calls `set_report_base_code(get_user_base_code(request.user))` once at the start of generation.
2. `get_user_base_code(user)` (`core/services/shared/base_currency.py:49`) resolves the currency by a fixed priority, independent of which currencies the user holds balances in: (a) `UserProfile.preferred_currency` if the user set one, else (b) the platform default `AppSettings['home_currency']`, else (c) the constant `PLATFORM_FALLBACK_CURRENCY = "EGP"`. So a user with balances in USD, EUR and EGP still reports in whichever one is their preferred/platform currency.
3. The code is stored in a thread-local (`core/reports/report_context.py`) so concurrent requests on the same worker don't leak one user's currency into another's; the ~100 builder call sites read it back via `get_report_base_code()`. Fallback is "EGP" only if an entry point forgot to set it.
4. All non-base rows are converted to that base: e.g. `build_balance_sheet/totals.py:79` and `exchange_rates.py:124` fetch `CurrencyConversionService.get_rates_to_base(base_code)` and multiply, and `bank_rows.py:24` flags rows whose currency differs from the base. Amounts themselves are stored per-currency plus a precomputed `amount_base` (skill rule), and Decimal is used throughout.

In short: multi-currency balances don't influence the choice — the choice is the user's preferred currency (falling back to the platform default, then EGP), and everything else is rate-converted into it.

## Work done

## Files changed (exact state)
- none

## Verification
Not applicable: no files were changed.

## Not run / open issues
- Browser E2E, real model quality and anything not listed above as PASSED were not verified by this run.

Tokens (as reported by the provider): in 41685, out 1031
