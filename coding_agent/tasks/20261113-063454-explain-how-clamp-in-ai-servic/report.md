# Task 20261113-063454-explain-how-clamp-in-ai-servic
Goal: Explain how clamp in ai/services/agent/settings.py keeps a setting inside its allowed range.
Status: ANSWERED

## Answer (no file changes were made)
`clamp(key, raw)` (ai/services/agent/settings.py:56-61) looks up the setting's (min, max, default) triple in the `LIMITS` dict (line 18), then converts `raw` with `int(float(str(raw)))` and pins it into range with `max(low, min(high, value))`. Anything below the minimum snaps up to `low`, anything above the maximum snaps down to `high`, and a value in between passes through unchanged. If the value can't be parsed as a number at all, the `ValueError` is caught and the range's `default` is returned instead. It's used on every read via `limits()` (line 64-65) and on every write via `validate_agent_settings` (line 97) — though there the raw value is already checked to be numeric first (line 94), so invalid input is rejected with an error rather than silently defaulted.

## Work done

## Files changed (exact state)
- none

## Verification
Not applicable: no files were changed.

## Not run / open issues
- Browser E2E, real model quality and anything not listed above as PASSED were not verified by this run.

Tokens (as reported by the provider): in 6563, out 260
