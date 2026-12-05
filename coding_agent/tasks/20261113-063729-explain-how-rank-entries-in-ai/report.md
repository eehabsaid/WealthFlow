# Task 20261113-063729-explain-how-rank-entries-in-ai
Goal: Explain how rank_entries in ai/services/codebase_search.py ranks search results.
Status: ANSWERED

## Answer (no file changes were made)
rank_entries (ai/services/codebase_search.py, lines 60-68) works like this:

1. **Tokenise the query** (`query_tokens`): splits the query into words with a regex that separates CamelCase/snake_case/numbers, lowercases them, drops words shorter than 3 chars, adds light stemming (strips a trailing 's' unless the word ends in ss/us/is, and 'ing'), then removes a stop-word list (`GENERIC`) of common code-question words like 'where', 'service', 'model', 'handle'.

2. **Early exit**: if there are no query tokens and no raw query, it just returns the first `limit` entries unranked.

3. **Score each entry** (`_score`, lines 47-57) as a weighted sum of token hits in four fields:
   - class name: 3.0 per matching token (W_NAME)
   - file path/location: 2.0 per match (W_PATH)
   - docstring: 1.0 per match (W_DOC)
   - method names: 1.0 per match, capped at 3 matches (W_METHOD)
   - plus a 5.0 bonus (W_EXACT) if the raw lowercase query is an exact substring of the entry's combined class name + location + docstring + methods — this keeps legacy lookups like 'ExpenseService' ranking that class first.

4. **Filter and sort**: keep only entries with score > 0, sort by score descending, with ties broken by shorter `location` path (interpreted as more central), and return the first `limit` (default 50).

It's pure token matching — no embeddings or LLM, by design (see the module docstring).

## Work done

## Files changed (exact state)
- none

## Verification
Not applicable: no files were changed.

## Not run / open issues
- Browser E2E, real model quality and anything not listed above as PASSED were not verified by this run.

Tokens (as reported by the provider): in 5857, out 465
