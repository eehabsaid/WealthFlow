# Task 20261112-091247-explain-how-the-ai-chat-pipeli
Goal: Explain how the AI chat pipeline decides between a deterministic answer and an LLM call.
Status: ANSWERED

## Answer (no file changes were made)
The decision happens in the chat view before any LLM call, in a layered order (ai/views/ai_chat/ai_chat_core_views/__init__.py, AIChatView.post):

1. Stage 1 (understand_stage.py) runs a deterministic, LLM-free pass that classifies domain/intent.
2. Export follow-ups and Agent mode are checked first (their own paths).
3. Stage 1b — the direct-answer shortcut: the view calls try_direct_answer(...), which lands in the query engine (ai/services/query_engine/engine.py, answer()). The engine:
   - Checks the per-user kill switch AISetting 'ai_direct_answers' (is_enabled); if off and not forced (e.g. an export request), it returns None → LLM pipeline, with reason 'kill_switch'.
   - Runs a deterministic router, route(text, ...) in slots.py, which returns a Routing with status ready/unclear/incomplete/analytic and a capability + slots.
   - If the router is 'unclear' (or 'incomplete' needing LLM) and direct answers are on, it makes exactly ONE short slot-filling LLM call (llm_slots.fill_with_llm) to disambiguate; that's the only LLM use on the deterministic path.
   - If routing is 'ready' and the capability exists, it executes the capability's executor and renders a code-generated answer (0 LLM calls), returns {content, tool_calls, sources} → the view finalizes immediately (trace.skip_remaining('direct_answer')).
   - If routing is not ready, or the executor raises, it returns None (reasons like 'executor_error') and the LLM pipeline runs unchanged.
   - 'analytic' questions don't get a direct answer but attach computed facts (facts_request) for the model.
4. If no direct answer: for non-App domains, verified_for_model still fetches exact computed rows for the model; then the pipeline falls through in order: investigator (should_go_direct) → workflow pipeline (how/where/should questions) → optional multi-agent orchestrator → the default staged pipeline (runner.py: Retrieve → Reason (first real LLM call) → Tool → Validate → Respond).

So the rule is: deterministic router (slots.py) decides; 0 LLM calls when it routes 'ready' to a registered capability, 1 short LLM slot-fill call when uncertain, otherwise None and the full LLM pipeline handles it. Every decision is recorded on the 'route' PipelineTrace stage.

## Work done

## Files changed (exact state)
- none

## Verification
Not applicable: no files were changed.

## Not run / open issues
- Browser E2E, real model quality and anything not listed above as PASSED were not verified by this run.

Tokens (as reported by the provider): in 60149, out 1048
