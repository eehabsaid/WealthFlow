# Task 20261112-085758-explain-how-the-balance-model-
Goal: Explain how the balance model tracks multiple currencies and how conversion is applied when displaying a total.
Status: ANSWERED

## Answer (no file changes were made)
How the balance model handles multiple currencies

1. Storage — each balance is kept in its own currency.
   `BalanceEntry` (core/models/balance/balance_entry.py) has a `currency` FK (to `Currency`) and an `amount` Decimal(18,2). There is no single global balance; a user can hold cash/bank/gold/certificate entries in any mix of currencies. The same pattern applies to `Expense`, which stores `amount` + `currency` alongside `amount_base` and `exchange_rate`.

2. Base currency resolution — one place answers 'what is this user's currency'.
   `core/services/shared/base_currency.py`:
   - `get_user_base_code(user)`: user's `UserProfile.preferred_currency` → platform `AppSettings.home_currency` → `PLATFORM_FALLBACK_CURRENCY` ("EGP").
   - `base_rates(user)`: returns a dict `code -> value of one unit of that currency in the user's base currency`, built via `CurrencyConversionService.get_rates_to_base(...)`. So the base currency maps to 1 and every other code maps to its exchange rate into the base.

3. Conversion when displaying a total.
   - `NetWorthDataAccessMixin` (core/services/balance/net_worth_service/data_access.py) caches `_base_code()` and `_latest_rates()` per request and exposes `_converted_base(amount, currency_code, rates)`.
   - The actual math is `converted_base()` in `core/services/balance/net_worth_calculations.py`: `amount * rates.get(code)` — a blank code is treated as already being in the base currency, an unknown code contributes 0 (via `_to_float` returning 0.0).
   - `portfolio.py` sums each entry/certificate through `_converted_base(...)` so the final net-worth total is expressed entirely in the user's base currency, while the stored rows stay untouched in their original currency.

4. Consistency when the base currency changes.
   `set_user_base_currency()` (base_currency.py) validates the new code and, in one transaction, calls `recalculate_base_amounts(user, old_code, code)` so stored `amount_base` values on expenses etc. are recomputed; the net-worth display path itself always re-derives totals from live rates, so display totals track the latest exchange rates automatically.

In short: amounts are stored per-currency (Decimal, never float), and totals are computed by multiplying each amount by its rate from the `base_rates` map into the user's base currency — no balances are rewritten at display time.

## Work done

## Files changed (exact state)
- none

## Verification
Not applicable: no files were changed.

## Not run / open issues
- Browser E2E, real model quality and anything not listed above as PASSED were not verified by this run.

Tokens (as reported by the provider): in 26232, out 943
