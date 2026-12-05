# Task 20261113-063503-explain-how-document-max-token
Goal: Explain how document_max_tokens in ai/services/agent/settings.py limits the output size of a document.
Status: ANSWERED

## Answer (no file changes were made)
document_max_tokens in ai/services/agent/settings.py computes the output-token limit for one document-writing model call. It reads the persisted ai_document_max_tokens setting (clamped by LIMITS to a min of 1024, max 32768, default 6000), then caps it against the model's context window: the context size is taken from provider.user_options.context_size or the global ai_context_size setting (default 4096), and the result is max(1024, min(want, window - PROMPT_RESERVE)) where PROMPT_RESERVE = 3500 tokens are reserved for the document-writing prompt (screen data + app guide + rules). So a document can never request more output tokens than the window leaves after the prompt, and never less than 1024. This limit is passed to the provider by callers (ai/services/investigation/compose.py and ai/views/ai_chat/chat_pipeline/document_request.py) as the per-call output token cap, so the model server stops generation at that length instead of silently cutting it mid-document.

## Work done

## Files changed (exact state)
- none

## Verification
Not applicable: no files were changed.

## Not run / open issues
- Browser E2E, real model quality and anything not listed above as PASSED were not verified by this run.

Tokens (as reported by the provider): in 11707, out 329
