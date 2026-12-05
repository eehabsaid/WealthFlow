# Task 20261116-112743-where-is-fetch-grounding-busin
Goal: Where is `fetch_grounding_business_data` (defined in `ai/services/context_builder_service/business_data.py`) used in this project? List the files and say what each one does with it. Answer only; do not plan or change anything.
Status: ANSWERED

## Answer (no file changes were made)
fetch_grounding_business_data is used in exactly two places:

1. ai/services/context_builder_service/business_data.py — this is where the function is defined (line 33): it deterministically gathers business-data grounding (balances, certificates, expenses, salary, fixed assets/gold, market data) for a user query and returns (sources, high_priority_blocks, low_priority_blocks).

2. ai/services/context_builder_service/service.py — the only caller. It imports the function (line 19) and calls it at line 162 inside the context-building method: biz_sources, biz_high, biz_low = fetch_grounding_business_data(user, user_query). It then extends its sources list and high/low priority block lists with the results, records block ownership for fair budget sharing, and feeds those blocks into the budgeted "=== FINANCIAL CONTEXT DATA ===" section of the system prompt. It is prioritized ahead of the generic advisor blocks because it is the literal answer to what the user asked.

No other files reference it (the only other grep hit is the task description itself in scripts/traj_tasks.json).

## Work done

## Files changed (exact state)
- none

## Verification
Not applicable: no files were changed.

## Not run / open issues
- Browser E2E, real model quality and anything not listed above as PASSED were not verified by this run.

Tokens (as reported by the provider): in 8494, out 353
