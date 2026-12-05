# Task 20261116-103339-explain-what-the-function-all-
Goal: Explain what the function `all_refusals` in `ai/services/scope_text.py` does and when it is called. Answer only; do not plan or change anything.
Status: ANSWERED

## Answer (no file changes were made)
`all_refusals()` in `ai/services/scope_text.py` (line 55) builds and returns the set of every possible refusal wording the AI can produce: the generic no-information text (`ai_scope_no_info`) plus the domain-specific variants (`ai_scope_refused_business`, `ai_scope_refused_app`, `ai_scope_refused_locked`) with their `current`/`other` domain-name placeholders filled in — all of them in each of the four UI languages (en, ar, fr, de). In other words it enumerates the exact strings that `refusal()` (line 43) can generate.

It is called from exactly one place: `is_no_info(content)` in `ai/services/domain_scope.py` (line 40-41), which does `str(content).strip() in scope_text.all_refusals()` to recognize a saved refusal reply. `is_no_info` is then used in two chat-pipeline spots: `response_finalizer.py`'s `is_non_answer()` (line 34) so that no file/download offer is ever attached to a refusal answer, and `chat_pipeline/investigate.py` (line 117) to treat the reply as a no-information case. Tests in `core/tests/ai_pack/test_chat_domains.py` and `core/tests/ai_pack/from_ai/test_guide_files_and_refusals.py` also exercise it indirectly. In short: it is the reference set used at reply-finalization time to detect "this saved answer is a refusal" so the UI never offers it as an exportable file.

## Work done

## Files changed (exact state)
- none

## Verification
Not applicable: no files were changed.

## Not run / open issues
- Browser E2E, real model quality and anything not listed above as PASSED were not verified by this run.

Tokens (as reported by the provider): in 23249, out 592
