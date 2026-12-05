# Task 20261116-122838-how-does-the-class-basehistori
Goal: How does the class `BaseHistoricalRateProvider` in `core/integrations/historical_exchange_rate_provider/records.py` work? List its methods and say what each one is for. Answer only; do not plan or change anything.
Status: ANSWERED

## Answer (no file changes were made)
BaseHistoricalRateProvider (core/integrations/historical_exchange_rate_provider/records.py) is an ABC defining the interface ExchangeRateHistoryService uses to pull historical FX data from any source. Class attribute: SOURCE_NAME (str, defaults to 'unknown') — identifies the provider. Methods: (1) fetch_date(target_date) -> list[HistoricalRateRecord] — abstract; a subclass must implement it to return all known currency rates for that date, an empty list if no data, and it must never raise (log errors and return []). (2) fetch_range(start, end) -> dict[date, list[HistoricalRateRecord]] — concrete helper that iterates day by day over [start, end], calling fetch_date for each date and collecting results into a dict keyed by date; subclasses can override it for efficiency. It returns HistoricalRateRecord value objects (currency_code, currency_name, buy_rate, sell_rate, mid_rate, source, snapshot_date; all rates are Decimal).

## Work done

## Files changed (exact state)
- none

## Verification
Not applicable: no files were changed.

## Not run / open issues
- Browser E2E, real model quality and anything not listed above as PASSED were not verified by this run.

Tokens (as reported by the provider): in 5998, out 253
