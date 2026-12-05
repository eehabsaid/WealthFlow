# Task 20261113-063648-explain-how-try-direct-answer-
Goal: Explain how try_direct_answer in ai/services/direct_answers.py decides it can answer without the model.
Status: ANSWERED

## Answer (no file changes were made)
try_direct_answer (ai/services/direct_answers.py:50) is now a thin wrapper: it just calls answer() in ai/services/query_engine/engine.py, which decides whether the engine can answer with 0 LLM calls. The decision chain in engine.answer is: (1) auth — anonymous users get None (reason "anonymous"); (2) kill-switch — is_enabled(user) reads the AISetting 'ai_direct_answers'; if OFF it returns None unless force=True (an explicit export request); (3) deterministic routing — route(text, category_lookup, previous) in query_engine/slots.py scores each registered capability's term patterns against the question, fills slots (periods via parse_time/TimeSpec, metric, group-by, filters like currency/karat/category) and produces a Routing with a status: ready, analytic, unclear, multi, incomplete, blocked, or none. Only status=='ready' with a built QueryRequest means the engine can answer; analytic/unclear/incomplete/blocked/multi/none all fall through (return None) so the normal LLM pipeline runs. (4) Optional one-call slot filling — if the switch is on and the router is 'unclear' (or 'incomplete' with needs_llm), fill_with_llm may resolve slots with a single short LLM call; if it still isn't 'ready', None. (5) Capability lookup — get_capability(request.capability) must exist in the registry. (6) Execute + render — render(cap.executor(user, request)) runs the capability's executor (deterministic DB queries) and renders the answer; any executor exception is caught and falls back to the LLM pipeline (reason executor_error). On success it returns {content, tool_calls, sources} and records path='engine' plus the routing decision in the info dict ([AI-PIPELINE] trace). The legacy _match_salary helper in direct_answers.py is kept only for regression tests of the old wording rules; it no longer drives routing.

## Work done

## Files changed (exact state)
- none

## Verification
Not applicable: no files were changed.

## Not run / open issues
- Browser E2E, real model quality and anything not listed above as PASSED were not verified by this run.

Tokens (as reported by the provider): in 22790, out 623
