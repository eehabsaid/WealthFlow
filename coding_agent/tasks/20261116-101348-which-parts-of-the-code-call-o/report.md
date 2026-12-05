# Task 20261116-101348-which-parts-of-the-code-call-o
Goal: Which parts of the code call or import `build_data_slice` from `core/ai_pack/knowledge/data_slice.py`? Say briefly what each caller needs it for. Answer only; do not plan or change anything.
Status: ANSWERED

## Answer (no file changes were made)
Two places import/call `build_data_slice` from `core/ai_pack/knowledge/data_slice.py`:

1. `core/ai_pack/pack.py` (lines 33–35): the `_data_slice` wrapper imports it and is registered as the `data_slice` extension hook (`reg.add_extension("data_slice", _data_slice)`, line 65). It needs it to provide the host-pack implementation of the data-slice hook that the `ai/` layer calls generically.

2. The indirect caller is `ai/views/ai_chat/chat_pipeline/workflow.py` (line 54), which calls `ak.build_data_slice(user)` — that name comes from `ai/services/app_knowledge/__init__.py` (line 24), whose `build_data_slice` does NOT import the core function itself; it dispatches through the `ext("data_slice")` hook registered by the pack. It needs the slice as a short, owner-scoped description of the user's own setup (base currency, owned asset types, bank count, expense categories) to include as optional context in workflow how/where/should chat answers.

So the real consumer is the AI chat workflow pipeline; `core/ai_pack/pack.py` is the only direct importer, acting as the WealthFlow host adapter.

## Work done

## Files changed (exact state)
- none

## Verification
Not applicable: no files were changed.

## Not run / open issues
- Browser E2E, real model quality and anything not listed above as PASSED were not verified by this run.

Tokens (as reported by the provider): in 26720, out 668
