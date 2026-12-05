# Task 20261116-114304-describe-the-inputs-and-the-re
Goal: Describe the inputs and the return value of `answer_expenses` in `core/ai_pack/direct/expense_direct.py`, and any case where it returns early or raises. Answer only; do not plan or change anything.
Status: ANSWERED

## Answer (no file changes were made)
`answer_expenses(user: Any, intent: str, period: tuple[int, int]) -> str` (core/ai_pack/direct/expense_direct.py, line 54). Inputs: `user` — the owner (passed through to the executor for owner-scoped queries); `intent` — one of "total", "daily", or "category" (as produced by `match_expense_intent`); `period` — a `(year, month)` tuple for the single month being queried. It builds a group key from a dict `{"total": "", "daily": "day", "category": "category"}` and returns a rendered text answer: `render(run(user, QueryRequest("expenses", metric="total", group_by=group, periods=[period])))`, i.e. the string rendered by the shared expenses executor — same output as before the engine migration. Return value: a `str` (the rendered expense answer). Early returns: none. Raises: it performs a direct dict lookup `[intent]`, so any `intent` other than "total", "daily", or "category" raises `KeyError`; errors from the imported `run`/`render` (e.g. missing data or conversion issues in the executor) propagate to the caller.

## Work done

## Files changed (exact state)
- none

## Verification
Not applicable: no files were changed.

## Not run / open issues
- Browser E2E, real model quality and anything not listed above as PASSED were not verified by this run.

Tokens (as reported by the provider): in 5602, out 361
