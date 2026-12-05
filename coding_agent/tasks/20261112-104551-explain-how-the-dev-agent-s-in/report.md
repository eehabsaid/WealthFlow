# Task 20261112-104551-explain-how-the-dev-agent-s-in
Goal: Explain how the dev agent's index.py decides a file is stale and needs re-indexing.
Status: ANSWERED

## Answer (no file changes were made)
The dev agent's index (ai/dev_agent/core/index.py) treats a file as stale by comparing a live filesystem manifest against the manifest saved in .index_state.json. Concretely: _walk() collects code files (.py/.js/.ts/.css/.html) from the configured index roots, skipping excluded folders. _live_manifest() stats each file and records mtime_ns, size, and a sha256 digest of its bytes (digest is None if the file is over MAX_BYTES = 1 MB or unreadable). detect_changes() then diffs this live manifest against the previous one stored in self._state['manifest']: a file is 'added' if its path is new, 'removed' if it vanished, and 'modified' if it exists in both but any of sha256, mtime_ns, or size differs. A 'renamed' pair is detected when an added path and a removed path share the same sha256 digest. The whole index is marked stale if any of added/removed/modified/renamed is non-empty (stale = bool(...)). is_stale() just returns that flag, and get()/ensure_current()/search() call refresh() to rebuild when stale (a full walk + re-index, then the new manifest and timestamp are persisted).

## Work done

## Files changed (exact state)
- none

## Verification
Not applicable: no files were changed.

## Not run / open issues
- Browser E2E, real model quality and anything not listed above as PASSED were not verified by this run.

Tokens (as reported by the provider): in 18069, out 413
