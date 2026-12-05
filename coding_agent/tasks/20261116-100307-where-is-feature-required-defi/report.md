# Task 20261116-100307-where-is-feature-required-defi
Goal: Where is `feature_required` (defined in `ai/host.py`) used in this project? List the files and say what each one does with it. Answer only; do not plan or change anything.
Status: ANSWERED

## Answer (no file changes were made)
`feature_required` is defined in `ai/host.py:53` (a hook that delegates to `core.services.billing.feature_required`). Its usages:

1. **ai/urls_chat.py** — imports it (`from ai.host import feature_required`) and wraps every AI chat/speech route (`api/financial-advisor/ai/...`: speech capabilities/transcribe/synthesize, chat, voice chat, voice sentence poll, conversation list/detail/search, attachment upload/detail, block confirm/cancel, message rewind/export/feedback, progress, chat mode, memory list/detail, stop) with `feature_required("allows_ai_workspace")`, gating each view behind the AI workspace plan flag.

2. **ai/urls_platform.py** — imports it, assigns `_ai = feature_required("allows_ai_workspace")` once, and uses `_ai(...)` to gate all AI-platform routes: knowledge list/detail and the AI prompt library routes (categories, list, detail, favorite, use, duplicate).

3. **core/ai_pack/urls.py** — imports it and gates `api/financial-advisor/ai/insights/` (AIInsightsView) with `feature_required("allows_ai_workspace")`.

Related but not direct consumers: `core/ai_pack/host.py` imports `feature_required` from `core.services.billing` and re-exports it as the pack's host hook (this is what `ai/host.py`'s definition ultimately calls); `core/services/billing/{decorators.py,__init__.py}` define/export the real decorator. Docs and tests that mention it: `coding_agent/skills/django-architecture.md`, `core/tests/billing/test_support.py` (test setup for the gate), `.continue/AI_WORK_LOG.md`.

## Work done

## Files changed (exact state)
- none

## Verification
Not applicable: no files were changed.

## Not run / open issues
- Browser E2E, real model quality and anything not listed above as PASSED were not verified by this run.

Tokens (as reported by the provider): in 9894, out 623
