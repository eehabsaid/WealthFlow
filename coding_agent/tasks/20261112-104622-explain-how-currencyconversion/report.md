# Task 20261112-104622-explain-how-currencyconversion
Goal: Explain how CurrencyConversionService picks which ExchangeRate row to use when converting an old expense's amount.
Status: ANSWERED

## Answer (no file changes were made)
CurrencyConversionService picks the ExchangeRate row in get_latest_buy_rate() (core/services/shared/currency_conversion_service.py): it first short-circuits to 1.0 if the currency equals the current pivot code (get_rate_pivot_code(), an AppSettings value, legacy default EGP) or is empty. Otherwise it queries ExchangeRate.objects.filter(currency_code__iexact=code), and if a target_date is passed (this is what ExpenseService passes when converting an old expense's amount) adds .filter(fetched_at__date__lte=target_date). It then orders by -fetched_at, -id and takes .first() — i.e. the most recently fetched row for that currency that was recorded on or before the expense date (the -id tie-breaks same-timestamp rows deterministically). If no row exists, or the row's buy_rate is missing/<= 0, it silently falls back to Decimal("1.000000"). strict_rate() (the variant ExpenseService uses) does the same per-currency existence check first and raises ValueError('exchange_rate_missing') instead of guessing. The chosen row's buy_rate is the rate against the pivot currency, so calculate_exchange_rate() combines two such rows: (buy_rate_of_from / buy_rate_of_to), quantized to 6 decimals with ROUND_HALF_UP; convert_amount() multiplies the amount (or uses a custom_rate if provided) and rounds to 2 decimals.

## Work done

## Files changed (exact state)
- none

## Verification
Not applicable: no files were changed.

## Not run / open issues
- Browser E2E, real model quality and anything not listed above as PASSED were not verified by this run.

Tokens (as reported by the provider): in 10774, out 449
