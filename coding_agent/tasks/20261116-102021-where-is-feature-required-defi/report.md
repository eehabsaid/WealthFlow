# Task 20261116-102021-where-is-feature-required-defi
Goal: Where is `feature_required` (defined in `ai/host.py`) used in this project? List the files and say what each one does with it. Answer only; do not plan or change anything.
Status: ANSWERED

## Answer (no file changes were made)
`feature_required` is defined in `ai/host.py` (line 53) as a view-decorator hook: it delegates to the `AI_FEATURE_GATE` hook (set by the host), defaulting to open. It is used in three files:

1. **`ai/urls_chat.py`** — imports it (line 5) and wraps every AI chat/speech route with `feature_required("allows_ai_workspace")`: speech capabilities/transcribe/synthesize, AI chat, voice chat + sentence poll, conversation list/detail/search, attachment upload/detail, block confirm/cancel, message rewind/export/feedback, progress, chat mode, memory list/detail, and AI stop views.

2. **`ai/urls_platform.py`** — imports it (line 4) and stores it in a module-level alias `_ai = feature_required("allows_ai_workspace")` (line 6) to apply the same plan gate to the platform AI routes defined there.

3. **`core/ai_pack/urls.py`** — imports it (line 4) and wraps the `api/financial-advisor/ai/insights/` route (`AIInsightsView`) with `feature_required("allows_ai_workspace")` (line 8).

Note: there is a separate, same-named `feature_required` in `core/services/billing/decorators.py` (re-exported from `core/services/billing/__init__.py`) — that is the billing plan/feature decorator, distinct from the `ai/host.py` hook version; `core/ai_pack/host.py` bridges it by importing the billing one and returning `feature_required(flag)` as the gate.

## Work done

## Files changed (exact state)
- none

## Verification
Not applicable: no files were changed.

## Not run / open issues
- Browser E2E, real model quality and anything not listed above as PASSED were not verified by this run.

Tokens (as reported by the provider): in 10175, out 545
