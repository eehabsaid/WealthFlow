# Task 20261116-121550-summarize-the-module-ai-doc-en
Goal: Summarize the module `ai/doc_engine/providers.py`: its purpose and its public functions. Answer only; do not plan or change anything.
Status: ANSWERED

## Answer (no file changes were made)
ai/doc_engine/providers.py (30 lines) provides two small JSON-file loaders for the doc engine, both defaulting to paths defined in ai/doc_engine/config.py. Public classes: ManifestProvider(path=MANIFEST_FILE) with a load() method that reads and parses the manifest JSON file, returning the parsed object or None on any error (logging the failure); ContentProvider(path=CONTENT_FILE) with a load() method that reads and parses the content JSON file, returning the parsed object or {} on error (logging the failure). No other public functions are defined; the module's only imports are json, logging, and the two config constants.

## Work done

## Files changed (exact state)
- none

## Verification
Not applicable: no files were changed.

## Not run / open issues
- Browser E2E, real model quality and anything not listed above as PASSED were not verified by this run.

Tokens (as reported by the provider): in 4957, out 184
