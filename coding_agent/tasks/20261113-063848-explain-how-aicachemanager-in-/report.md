# Task 20261113-063848-explain-how-aicachemanager-in-
Goal: Explain how AICacheManager in ai/services/cache_manager.py caches and invalidates answers.
Status: ANSWERED

## Answer (no file changes were made)
AICacheManager (ai/services/cache_manager.py) is a thread-safe, in-memory singleton cache. It holds a dict `_store` where each value is `{"value": ..., "timestamp": time.time(), "ttl": float}`. Caching: `set(key, value, ttl_seconds=600.0)` stores the entry under a stripped string key with the current timestamp and TTL (default 10 minutes). Reading: `get(key)` looks up the key under `_store_lock`; if the entry has a positive TTL and `now - timestamp > ttl`, it deletes the entry and returns None (lazy expiry), otherwise it returns the cached value. Invalidation: `invalidate(key=None)` clears the entire store when called with no key, or pops a single key when given one. `stats()` returns the active entry count. The whole manager is read-only with respect to the database — it only manages in-process memory and uses a lock for thread safety.

## Work done

## Files changed (exact state)
- none

## Verification
Not applicable: no files were changed.

## Not run / open issues
- Browser E2E, real model quality and anything not listed above as PASSED were not verified by this run.

Tokens (as reported by the provider): in 5277, out 263
