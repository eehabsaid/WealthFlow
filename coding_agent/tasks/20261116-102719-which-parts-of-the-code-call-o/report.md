# Task 20261116-102719-which-parts-of-the-code-call-o
Goal: Which parts of the code call or import `build_data_slice` from `core/ai_pack/knowledge/data_slice.py`? Say briefly what each caller needs it for. Answer only; do not plan or change anything.
Status: ANSWERED

## Answer (no file changes were made)
Only one part of the code imports `build_data_slice` from `core/ai_pack/knowledge/data_slice.py`: `core/ai_pack/pack.py` (line 34), where it is wrapped in `_data_slice(user, *args, **kwargs)` (line 33–35). This wrapper is the AI pack's data-slice hook — it builds the compact per-user summary of the app's data (category names, etc.) that the AI chat pipeline (e.g. `ai/views/ai_chat/chat_pipeline/workflow.py`) injects as context when answering workflow questions. (The `ai.services.app_knowledge` package has its own separately-defined `build_data_slice` and does not use the core one.)

## Work done

## Files changed (exact state)
- none

## Verification
Not applicable: no files were changed.

## Not run / open issues
- Browser E2E, real model quality and anything not listed above as PASSED were not verified by this run.

Tokens (as reported by the provider): in 17064, out 543
