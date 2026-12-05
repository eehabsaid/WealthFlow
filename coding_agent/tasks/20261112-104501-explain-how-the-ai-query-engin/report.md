# Task 20261112-104501-explain-how-the-ai-query-engin
Goal: Explain how the AI query engine's capability router breaks a tie when two capabilities score equally.
Status: ANSWERED

## Answer (no file changes were made)
It doesn't break the tie at all — it flags the ambiguity. In ai/services/query_engine/slots.py, route() scores every capability with score() (sum of matched term weights) and sorts descending: ranked = sorted(((score(c, q), c) for c in caps), key=lambda x: -x[0]) (line 151). Python's sort is stable, so if two capabilities score equally they keep the order they appear in the registry (the provider-registration order from ai/services/query_engine/registry.py), and the first one becomes `top`. But then the margin check kicks in: margin = top - second (line 176). If second >= 2 and margin < 2 — which is exactly the case of an equal non-zero score — the router returns status "multi" with reason "several_capabilities" (lines 177-179), i.e. it does NOT execute the capability deterministically; the ambiguity is passed upstream. A near-tie with margin == 1 is handled separately: status "unclear", needs_llm = True, reason "ambiguous_capability", confidence 0.5 (lines 187-191), so an LLM slot-filling call gets a chance to disambiguate. The deterministic "ready" path (confidence 0.85/0.95) only runs when the margin is >= 2. In short: equal scores -> "multi"/"several_capabilities" (or "unclear" + LLM when the gap is 1); the registry order only decides which capability name is reported as the top, not which one gets executed.

## Work done

## Files changed (exact state)
- none

## Verification
Not applicable: no files were changed.

## Not run / open issues
- Browser E2E, real model quality and anything not listed above as PASSED were not verified by this run.

Tokens (as reported by the provider): in 14333, out 701
