# Task 20261112-085918-explain-how-a-currency-exchang
Goal: Explain how a currency exchange-rate history entry is created and how it's used in reports.
Status: ANSWERED

## Answer (no file changes were made)
## How an exchange-rate history entry is created

**Model** — `ExchangeRateHistory` (`core/models/exchange_rate_history.py`): one row per `(currency_code, snapshot_date)` (enforced by `unique_together`). It stores `buy_rate`/`sell_rate`/`mid_rate` as `Decimal(14,6)`, `source`, the original `fetched_at` (preserved from the live `ExchangeRate` row, never the archive-time clock), `archived_at` (auto_now_add), and `snapshot_date` (the date portion of `fetched_at`). The model docstring says it is analytical-only and all access must go through `ExchangeRateHistoryService`.

**Creation path** — `ExchangeRateHistoryService` (`core/services/exchange_rate_history_service/`) is a mixin package:
1. **Daily archive** (`archive_mixin.py`): when `ExchangeRateService.refresh_latest_rates()` (`core/services/shared/exchange_rate_service.py:58`) runs, it calls `archive_current_rates()` *before* deleting/rewriting `core_exchangerate`. It reads all current `ExchangeRate` rows, derives each `snapshot_date` from `fetched_at` (UTC), skips currencies that already have a snapshot for that date (checked via `values_list("currency_code", "snapshot_date")`), and `bulk_create`s the rest with `ignore_conflicts=True` inside `transaction.atomic()`. Failures are caught and logged, never raised, so an archive error can't block a rate refresh.
2. **Backfill** (`import_mixin.py`, invoked by the `backfill_exchange_rate_history` management command): pulls historical rates from the `historical_exchange_rate_provider` integration and bulk-inserts batches the same way.

## How it's used in reports

Read side is `query_mixin.py`:
- `get_rate_on_date(code, date)` — canonical single-day lookup (returns the row or None).
- `get_rate_range(code, start, end)` — lazy ordered QuerySet for a date range.
- `get_rate_series_in_base(code, base, start, end)` — converts the archived series (stored against the platform rate pivot) into the viewer's own base currency: `rate = mid(currency)/mid(base)` for the *same* snapshot day; days where the base has no archived rate are skipped and counted rather than guessed. Returns `(list[RebasedRate], skipped_days)`.

**Main consumer** is the financial-advisor performance report (`core/services/financial_advisor/performance_service.py:105`): for up to 3 candidate currencies over the last 90 days it calls `get_rate_series_in_base` with `get_user_base_code(owner)`, then builds a timeseries (`snapshot_date`, `mid_rate`, 7-day and 30-day rolling moving averages) and 7/30/90-day trend figures for the report. Tests: `core/tests/rates_and_automation/test_exchange_rate_archive.py`, `test_exchange_rate_queries.py`, and `core/tests/financial_advisor/test_performance_rebase.py`.

## Work done

## Files changed (exact state)
- none

## Verification
Not applicable: no files were changed.

## Not run / open issues
- Browser E2E, real model quality and anything not listed above as PASSED were not verified by this run.

Tokens (as reported by the provider): in 69414, out 1219
