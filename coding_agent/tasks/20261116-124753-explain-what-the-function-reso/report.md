# Task 20261116-124753-explain-what-the-function-reso
Goal: Explain what the function `resolve_domain` in `ai/services/domains.py` does and when it is called. Answer only; do not plan or change anything.
Status: ANSWERED

## Answer (no file changes were made)
`resolve_domain(requested="")` in `ai/services/domains.py` decides which chat domain an AI question runs in. It reads the sysadmin-enabled domains via `enabled_domains()` (the two domains are `business_data_analysis` and `app_features_architecture`, toggled by the `ai_domain_business` / `ai_domain_app` AISettings, both on by default and at least one always stays on). If the requested domain is in the enabled set, it returns it; otherwise, if exactly one domain is enabled, it forces that one (the browser's choice is ignored); if both are enabled and nothing was requested, it returns `""` meaning "infer". It is called in stage 1 ("Understand") of the AI chat request pipeline, in `ai/views/ai_chat/ai_chat_core_views/understand_stage.py` (`understand_request`), with the client's `question_domain` body field, before the LLM understanding step. Covered by tests in `core/tests/ai_pack/test_chat_domains.py`.

## Work done

## Files changed (exact state)
- none

## Verification
Not applicable: no files were changed.

## Not run / open issues
- Browser E2E, real model quality and anything not listed above as PASSED were not verified by this run.

Tokens (as reported by the provider): in 12425, out 363
