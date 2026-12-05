# Task 20261116-131850-describe-the-inputs-and-the-re
Goal: Describe the inputs and the return value of `train` in `core/ai_pack/training_families/banking.py`, and any case where it returns early or raises. Answer only; do not plan or change anything.
Status: ANSWERED

## Answer (no file changes were made)
`train(user, langs, rng)` in `core/ai_pack/training_families/banking.py` (lines 19–69) takes three inputs: `user` (the owner, used for all owner-scoped queries), `langs` (list of languages passed to `expand`), and `rng` (a random generator passed to `expand`). It returns a `list` — the accumulated training examples (`out`) built by appending `expand(...)` results for three sections: bank/cash balances (`bank_balance`), posted bank interest by year (`bank_interest_year`), and certificate interest history by year (`certificate_interest_year`), each only when the section's `rows(user, ...)` queryset is not `None`, each group total is nonzero (`nonzero([total])`), and (for the first two sections) the user has at least one bank (`banks` non-empty). There is no explicit early return: it always falls through to `return out` at line 69 (which may be an empty list, e.g. when no banks exist or all totals are zero). It contains no explicit `raise`; any exceptions would come only from the helpers or Django ORM (e.g. `rows`, `expand`, or a database error), none of which are raised directly in this function.

## Work done

## Files changed (exact state)
- none

## Verification
Not applicable: no files were changed.

## Not run / open issues
- Browser E2E, real model quality and anything not listed above as PASSED were not verified by this run.

Tokens (as reported by the provider): in 6040, out 371
