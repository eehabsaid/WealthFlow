# Task 20261113-063804-explain-how-effective-limit-in
Goal: Explain how effective_limit in ai/services/usage/limits.py decides a user's monthly token limit.
Status: ANSWERED

## Answer (no file changes were made)
effective_limit(user) in ai/services/usage/limits.py (lines 29-36) resolves a user's monthly token limit in two steps:

1. Per-user row first: it looks up the AISetting row for key USER_LIMIT_KEY ("ai_monthly_token_limit", a sysadmin-written per-user setting). The stored value is parsed to an int via _as_int (blank or non-numeric values become None).
2. If the user has a valid per-user value, that value wins and is clamped to be non-negative (max(own_val, 0)). A value of 0 means "unlimited for this user" (the caller limit_status only treats limit > 0 as a real cap).
3. Only if the per-user row is absent or blank/invalid does it fall back to the global default: AISetting.get(DEFAULT_LIMIT_KEY, "0") where DEFAULT_LIMIT_KEY is "ai_default_monthly_token_limit" (a global sysadmin row; 0/empty = unlimited), again clamped to >= 0.

So the resolution order is: explicit per-user limit (sysadmin-set, blank = inherit) → global default limit → 0, where 0 means unlimited. Note this limit only takes effect for users who run on the general AI settings (uses_general_settings); users on their own settings are never limited — that's enforced in limit_status, which forces limit = 0 when use_general is false. The usage itself is counted per calendar month from assistant AIMessage prompt_tokens + completion_tokens (used_tokens).

## Work done

## Files changed (exact state)
- none

## Verification
Not applicable: no files were changed.

## Not run / open issues
- Browser E2E, real model quality and anything not listed above as PASSED were not verified by this run.

Tokens (as reported by the provider): in 8925, out 446
