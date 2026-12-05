# Task 20261116-121607-describe-the-inputs-and-the-re
Goal: Describe the inputs and the return value of `apply_semantic_bonus` in `ai/services/providers/registry/scoring_semantic.py`, and any case where it returns early or raises. Answer only; do not plan or change anything.
Status: COMPLETED

## Work done
- P1 Read scoring_semantic.py: done - ### `apply_semantic_bonus` (ai/services/providers/registry/scoring_semantic.py:40)

**Signature:**
```python
def apply_semantic_bonus(
    scores: dict[str, float],
    registry: dict[str, Any],
    query_str: str,
    build_meta_text: Callable[[Any], str],
) -> None:
```

**Inputs:**
| Parameter | Type | Description |
|---|---|---|
| `scores` | `dict[str, float]` | Provider → keyword (lexical) sc

## Files changed (exact state)
- none

## Verification
Overall: NOT VERIFIED (nothing ran)
Checks: 0 passed, 0 failed, 1 skipped, 0 not run
Automated tests: no automated test step was configured for these files
Browser E2E: NOT PERFORMED (no UI files changed, so it was not required)
- checks: SKIPPED - no files were written

## Not run / open issues
- Browser E2E, real model quality and anything not listed above as PASSED were not verified by this run.

Tokens (as reported by the provider): in 8300, out 1538

## Agent's own summary (unverified claims)
- ### `apply_semantic_bonus` (ai/services/providers/registry/scoring_semantic.py:40)

**Signature:**
```python
def apply_semantic_bonus(
    scores: dict[str, float],
    registry: dict[str, Any],
    query_str: str,
    build_meta_text: Callable[[Any], str],
) -> None:
```

**Inputs:**
| Parameter | Type | Description |
|---|---|---|
| `scores` | `dict[str, float]` | Provider → keyword (lexical) score map. **Mutated in place.** |
| `registry` | `dict[str, Any]` | Provider key → provider object, u
