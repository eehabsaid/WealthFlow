# Task 20261112-090907-explain-how-exchange-rate-hist
Goal: Explain how exchange_rate_history_service differs from the exchange_rate model.
Status: ANSWERED

## Answer (no file changes were made)
They are two different layers with different roles:

**ExchangeRate model** (`core/models/exchange_rate.py`) — the live, operational rate table.
- One row per currency per fetch; the latest row is the current rate. Ordering is by `-fetched_at`.
- Fields: currency_code/name, buy_rate, sell_rate, mid_rate, source, `fetched_at` (auto_now_add).
- No uniqueness constraint — it accumulates a new row on every fetch, so it is effectively an append-only feed of the most recent rate at each fetch time.
- `to_dict()` returns rates as `float`.
- Used by the fetch/sync flow and by `CurrencyConversionService` for current conversions.

**ExchangeRateHistoryService** (`core/services/exchange_rate_history_service/`) — a service (not a model) that is the single source of truth for all *historical* rate queries. It wraps the separate **ExchangeRateHistory** model (`core/models/exchange_rate_history.py`), which is an analytical archive:
- One row per `(currency_code, snapshot_date)` enforced by `unique_together` — a daily snapshot, not per-fetch.
- `snapshot_date` is always derived from the original `ExchangeRate.fetched_at`, never the system clock; `archived_at` records when the row was inserted.
- Rates stay `Decimal` throughout; `to_dict()` returns rate values as `str` to preserve precision (vs. the live model's `float`).
- The service (ArchiveMixin/ImportMixin/QueryMixin) guarantees: archive failures are fire-and-forget (never propagate), no duplicate snapshots (unique key + ignore_conflicts), a delta check (only archives when mid_rate differs beyond a 0.000001 tolerance), and query methods (get_rate_on_date, get_rate_range).
- All consumers (Financial Advisor, Portfolio Optimizer, forecasting, reports, analytics) must call the service rather than query the history model directly.

In short: `ExchangeRate` is the live per-fetch rate row used for current operations; `ExchangeRateHistoryService` is the governed, de-duplicated, Decimal-safe archive layer (backed by `ExchangeRateHistory`) for historical/analytics queries.

## Work done

## Files changed (exact state)
- none

## Verification
Not applicable: no files were changed.

## Not run / open issues
- Browser E2E, real model quality and anything not listed above as PASSED were not verified by this run.

Tokens (as reported by the provider): in 22547, out 732
