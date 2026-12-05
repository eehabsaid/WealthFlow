# Task 20261112-090926-explain-how-the-financial-advi
Goal: Explain how the financial advisor decides which capability (budgets, expenses, goals) a question belongs to.
Status: ANSWERED

## Answer (no file changes were made)
The financial advisor routes a question to a capability (budgets, expenses, goals, etc.) in two stages, both in `ai/services/query_engine/`:

1. **Deterministic keyword scoring** (`slots.py`, `route()`): Every data provider declares its capabilities once via `get_query_capabilities()` (collected and cached in `registry.py`). Each capability has a `terms` list of weighted regex patterns. The router scores every capability against the question with `score(cap, q)` — summing the weights of patterns that match — and ranks them (`ranked = sorted(..., key=-score)`). The highest-scoring capability is the winner. Then it checks the *margin* between the top and second score:
   - margin ≥ 2 (or 2nd score < 2) → status `ready`, confidence 0.85–0.95, executed directly with 0 LLM calls.
   - `margin == 1` or several capabilities tie (2nd ≥ 2, margin < 2) → status `unclear`/`multi` (`several_capabilities`), meaning the question is ambiguous between capabilities.
   - top score 0 → `no_capability`; a short follow-up question may be re-scored against the previous question's capability (`_follow_up`).
   It also fills slots (metric, group_by, time period, filters like currency/karat/side/category) for the chosen capability, and can mark the question `analytic` if it needs reasoning beyond a plain lookup.

2. **LLM slot-filling fallback** (`llm_slots.py`, `fill_with_llm()`): Only when deterministic routing is `unclear` does it make ONE short LLM call. The system prompt embeds a compact capability catalogue (`catalogue_for_prompt()` — each capability's key, metrics, group_by options, filters, time) and asks the model to return one JSON object picking `capability` plus slots. The reply is strictly validated against the capability declarations (`request_from_json` → `get_capability`); anything invalid, or a non-lookup question (advice/why/compare/forecast), returns `None` and the normal pipeline runs. This is gated by a wall-clock budget (`ai_query_llm_budget_s`) and a computed time estimate, and disabled via `ai_query_llm_slots`.

So: keyword/regex scoring decides the capability in the common case; an LLM only breaks ties or fills slots when the scoring is ambiguous, and its answer is never trusted unless it matches a declared capability.

## Work done

## Files changed (exact state)
- none

## Verification
Not applicable: no files were changed.

## Not run / open issues
- Browser E2E, real model quality and anything not listed above as PASSED were not verified by this run.

Tokens (as reported by the provider): in 60847, out 1130
