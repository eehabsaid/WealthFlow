# Task 20261116-125851-what-does-semantic-scores-in-a
Goal: What does `semantic_scores` in `ai/services/retrieval/embeddings.py` do? Explain it from the code. Answer only; do not plan or change anything.
Status: ANSWERED

## Answer (no file changes were made)
`semantic_scores(query, candidates)` (ai/services/retrieval/embeddings.py:112) computes cosine-similarity scores between a user query and a set of candidate texts, as a bonus retrieval signal alongside keyword scoring.

How it works:
1. It embeds the query via `_embed_query`, which first checks a 32-entry LRU (`_query_cache`) so repeated embeds of the same query in one turn (provider scoring + advisor-service scoring) don't cost another Ollama call. A miss calls `_embed`, which POSTs `{model, prompt}` to Ollama's `/api/embeddings` (URL and model from `AISetting`, defaults `http://localhost:11434` / `nomic-embed-text`, 5s timeout). `_embed` never raises: on any failure it sets a 120s circuit-breaker cooldown (`_failed_until`), logs, and returns None.
2. For each candidate `{key: description}`, it looks up a persistent module-level `_candidate_cache` (the candidate set — provider/service descriptions — doesn't change at runtime), embedding and caching the description on first use.
3. It scores each candidate with `_cosine` (dot product over the product of norms; 0.0 on length mismatch or zero vectors) and clamps to `max(0.0, ...)`, so the result is a dict `{key: similarity in [0,1]}`.

If the query embedding fails (service down, model not pulled, timeout, cooldown active) or any candidate embedding fails, it returns `None`; per the docstring the caller then falls back to keyword-only scoring, so an embedding outage degrades gracefully instead of breaking retrieval. Module-level `stats` counters (calls, failures, ms, cache hits, skips) and `stats_snapshot`/`stats_delta` let the pipeline trace report time spent here.

## Work done

## Files changed (exact state)
- none

## Verification
Not applicable: no files were changed.

## Not run / open issues
- Browser E2E, real model quality and anything not listed above as PASSED were not verified by this run.

Tokens (as reported by the provider): in 6379, out 522
