# Task 20261116-124814-what-parameters-does-compact-t
Goal: What parameters does `compact_tool_result` in `ai/services/tools/result_budget.py` take, what does it return, and what happens on bad input? Answer only; do not plan or change anything.
Status: ANSWERED

## Answer (no file changes were made)
`compact_tool_result(result: Any, max_chars: int | None = None, user: Any = None) -> str` — it returns a JSON string of `result` (via `json.dumps` with `default=str`, compact separators) that fits within a character budget. The limit is `max_chars` if given, otherwise `tool_result_max_chars(user)` = `max(4000, ai_context_token_budget * 4)` (default 2048 tokens → 8000 chars). Behavior: if the serialized result is within the limit it is returned as-is (non-dicts over the limit are hard-cut to `limit` chars + `…[TRUNCATED]`). For dicts over the limit it deep-copies and repeatedly halves the largest unprotected list (keys `instructions`, `_truncation`, `_explanation_metadata` are never touched, up to 60 passes), recording the cuts; if still too long it clips strings over 400 chars, adds a `_truncation` note explaining lists were cut (newest kept first, don't present as complete), and as a last resort hard-truncates to `limit` + `…[TRUNCATED]`. Bad input: `result` is not validated — any JSON-serializable value works (unserializable objects fall back to `str` via `default=str`); non-dict results skip the list-compaction path entirely. A non-numeric/invalid `ai_context_token_budget` setting is caught and falls back to 2048 tokens. It never raises on bad input; worst case you get a truncated string.

## Work done

## Files changed (exact state)
- none

## Verification
Not applicable: no files were changed.

## Not run / open issues
- Browser E2E, real model quality and anything not listed above as PASSED were not verified by this run.

Tokens (as reported by the provider): in 6044, out 421
