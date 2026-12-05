# Task 20261116-111758-where-is-propose-card-defined-
Goal: Where is `propose_card` (defined in `ai/services/actions/codefile.py`) used in this project? List the files and say what each one does with it. Answer only; do not plan or change anything.
Status: ANSWERED

## Answer (no file changes were made)
`propose_card` is defined in `ai/services/actions/codefile.py` (line 17) and is used in exactly one place in the project:

- **`ai/services/coding/tools.py`** — in the `propose_edit(user, params)` function (lines 59–65). After checking the local-dev/sysadmin guard (`_local_only`), it imports `propose_card` and calls it, passing through only the `path`, `old_str`, `new_str`, and `content` keys from the tool params. The function is a thin wrapper that delegates the actual card-proposal work to `propose_card`.

(The only other match, `scripts/traj_tasks.json`, is just a task-description file that mentions the symbol — not code usage.)

## Work done

## Files changed (exact state)
- none

## Verification
Not applicable: no files were changed.

## Not run / open issues
- Browser E2E, real model quality and anything not listed above as PASSED were not verified by this run.

Tokens (as reported by the provider): in 7792, out 327
