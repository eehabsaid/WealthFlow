# Task 20261116-114154-explain-what-the-function-add-
Goal: Explain what the function `add_salary_answers` in `core/ai_pack/tools/salary_answers.py` does and when it is called. Answer only; do not plan or change anything.
Status: ANSWERED

## Answer (no file changes were made)
`add_salary_answers(res, user, search_query)` in `core/ai_pack/tools/salary_answers.py` deterministically computes ready-made salary answers and prepends them to the `salary` block of the AI data-lookup result, because small local models misread long lists and yearly totals. It: (1) parses the query for a month+year (`_parse_month_year` via `ai.services.period_parser.find_periods`) and, if found, builds `requested_period_answer` by querying `SalaryEntry` rows for that owner/year/month and formatting the paid amounts in the user's primary currency (`_month_answer`); (2) if the query contains a "latest/last/recent/newest/current" word and `salary.latest_salary_entry` exists, adds `latest_paid_salary_answer` quoting its paid amount, month, year and company; (3) if the query names a year (19xx/20xx regex), adds `requested_year_entries` — every entry of that year (capped at `MAX_YEAR_ENTRIES`=120), sorted by year/month, with expected/paid/bonus formatted (`_year_entries`); and (4) replaces `res["salary"]` with `{**extra, **salary}` (a copy, so a cached dict is never mutated). It does nothing if `res["salary"]` isn't a dict.

It is called from `core/ai_pack/pack.py` in the `_salary_enricher` hook, registered via `reg.data_enrichers.append(_salary_enricher)`. `ai/services/tools/data_codebase.py` (line 90) runs every registered `data_enrichers` entry after building the data-lookup tool result, so `add_salary_answers` runs during the AI "query_application_data"/data-lookup tool flow when the result contains a `salary` dict. The same hook also appends `SALARY_INSTRUCTIONS` to `res["instructions"]` telling the model to use only these ready-made answers. It is also called directly in tests (`core/tests/ai_pack/test_query_engine_year_lists.py`).

## Work done

## Files changed (exact state)
- none

## Verification
Not applicable: no files were changed.

## Not run / open issues
- Browser E2E, real model quality and anything not listed above as PASSED were not verified by this run.

Tokens (as reported by the provider): in 22408, out 617
