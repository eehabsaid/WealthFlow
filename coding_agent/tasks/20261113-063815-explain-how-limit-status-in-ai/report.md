# Task 20261113-063815-explain-how-limit-status-in-ai
Goal: Explain how limit_status in ai/services/usage/limits.py reports usage against the limit.
Status: ANSWERED

## Answer (no file changes were made)
limit_status(user) in ai/services/usage/limits.py builds a dict with five fields. First it checks uses_general_settings(user): the user's USE_GENERAL_KEY AISetting flag (defaults to true when absent) decides whether the limits apply at all. If the user is on general settings, effective_limit(user) is used: the per-user USER_LIMIT_KEY row wins (parsed as int, clamped to >= 0, where 0 means unlimited), otherwise the global DEFAULT_LIMIT_KEY is used; if the user is NOT on general settings the limit is forced to 0. used = used_tokens(user) sums prompt_tokens + completion_tokens (each Coalesced to 0) over assistant-role AIMessage rows in the user's conversations created on or after the current month's first day (timezone.localtime-based month_start). The returned dict: 'use_general' (bool), 'limit' (int, 0 = unlimited), 'used' (int tokens this month), 'limited' (true only if on general settings AND limit > 0), and 'exceeded' (true only if limited AND used >= limit — i.e. usage is compared against the limit with >=, so reaching the limit already counts as exceeded).

## Work done

## Files changed (exact state)
- none

## Verification
Not applicable: no files were changed.

## Not run / open issues
- Browser E2E, real model quality and anything not listed above as PASSED were not verified by this run.

Tokens (as reported by the provider): in 5446, out 302
