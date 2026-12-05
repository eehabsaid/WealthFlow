# Task 20261116-105002-which-other-modules-of-this-pr
Goal: Which other modules of this project does `core/ai_pack/executors/certificates.py` import from, and what does it use each one for? Answer only; do not plan or change anything.
Status: ANSWERED

## Answer (no file changes were made)
core/ai_pack/executors/certificates.py imports from three other modules (all in the `ai` app, not `core`):

1. `ai.services.query_engine.labels` — imports `t`, the translation helper used to look up user-facing labels (e.g. `t(lang, "cert_none")`, column names like `t(lang, "col_bank")`) for the results it returns.

2. `ai.services.query_engine.spec` — imports `Capability, Metric, QueryRequest, QueryResult, Row`, the query-engine data types. `Metric` defines the recognized metrics (next_interest, maturity, list, summary); `QueryRequest` and `QueryResult` are the input/output of the `run` executor; `Row` builds table rows for the `list` metric; `Capability` declares the `certificates` capability (terms, metrics, executor, provider key) in `CAPABILITIES`.

3. `ai.services.query_engine.executors.common` — imports `cell`, `money`, `provider_data`. `provider_data("bank_certificates", user)` fetches the provider's summary/items data; `cell` wraps a value into a table cell; `money` formats currency amounts for the summary intro.

## Work done

## Files changed (exact state)
- none

## Verification
Not applicable: no files were changed.

## Not run / open issues
- Browser E2E, real model quality and anything not listed above as PASSED were not verified by this run.

Tokens (as reported by the provider): in 9663, out 342
