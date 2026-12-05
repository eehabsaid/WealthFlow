# Task 20261112-091327-explain-how-seed-data-py-popul
Goal: Explain how seed_data.py populates a fresh account with starter data.
Status: ANSWERED

## Answer (no file changes were made)
seed_data.py is a Django management command (core/management/commands/seed_data.py) that populates a fresh database with starter data ported from the original Excel workbook. It imports six static constants (COMPANIES, SALARY_DATA, CURRENCIES, BANKS, BALANCE_DATA, SETTINGS_DATA) from core.services.seed_data — the data was moved out of the command file to keep it under 200 lines, since Django's command auto-discovery only recognizes flat modules under management/commands/. Its handle() method seeds in dependency order, using get_or_create throughout so it's idempotent (safe to re-run):
1. Companies: for each dict in COMPANIES, Company.objects.get_or_create(name=..., defaults=dict) — e.g. NTG, Giza Systems, ElSewedyTechnology, Dedalus, Globemed, etc., each with display_name, group_name, color_hex and order.
2. Salary entries: SALARY_DATA is a dict of company_name -> list of (year, month, expected, paid[, bonus]) tuples. It looks up the Company by name, then get_or_create's a SalaryEntry per (company, year, month), defaulting bonus to 0 when a tuple has only 4 items.
3. Banks: get_or_create each Bank from BANKS by name, building a bank_map (name -> instance).
4. Currencies: get_or_create each Currency from CURRENCIES by code, building a currency_map (code -> instance).
5. Balance entries: for each row in BALANCE_DATA, resolve the bank and currency via the maps (bank may be None) and get_or_create a BalanceEntry keyed by (title, currency), with bank and amount in defaults.
6. App settings: get_or_create AppSettings rows keyed by key, with the value in defaults.
It prints a progress line per step and ends with a success message. Nothing is deleted or updated — existing rows are left as-is, only missing rows are created.

## Work done

## Files changed (exact state)
- none

## Verification
Not applicable: no files were changed.

## Not run / open issues
- Browser E2E, real model quality and anything not listed above as PASSED were not verified by this run.

Tokens (as reported by the provider): in 11011, out 580
