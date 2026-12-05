# Task 20261110-121925-investigate-the-complete-ai-ch
Goal: Investigate the complete AI chat request lifecycle in WealthFlow after the AI-folder refactor.

Trace the workflow from:
1. The frontend chat submission.
2. The Django URL and view handling.
3. The AI service and provider selection.
4. Tool execution, if applicable.
5. The response returned to the frontend.

Explain:
- Which files are responsible for each stage.
- How the selected provider and model are determined.
- Where conversation history is handled.
- How WealthFlow-specific finance tools are separated from the portable AI application.
- Which components would need to be configured in another Django project to enable basic AI chat.

Constraints:
- Investigation only. Do not modify any files.
- Follow actual imports and function calls; do not infer behavior from filenames.
- Identify any uncertainty rather than guessing.

Deliver a concise workflow diagram and file references.
Status: ANSWERED

## Answer (no file changes were made)
WealthFlow AI chat lifecycle (investigation only, no files changed):

1) Frontend submit — ai/static/ai/js/ai_chat_submit.js::_handleAIChatSubmit. If no conversation yet it POSTs /api/financial-advisor/ai/conversations/ to create one, then POSTs {message, conversation_id, question_domain, chat_mode, attachment_ids} to /api/financial-advisor/ai/chat/ (or /chat/voice/ for voice), with X-CSRFToken from wfGetCsrfToken(). Renders data.message.content, tool_calls, sources; polls progress separately (ai_progress.js).

2) URL + view — ai/urls.py -> ai/urls_chat.py routes 'api/financial-advisor/ai/chat/' to AIChatView in ai/views/ai_chat/ai_chat_core_views/__init__.py (package, <=200-line files). Flow in post(): _api_auth_required -> parse_json_body -> resolve_conversation + save_user_message (conversation_setup.py, AIMessage role=user saved FIRST) -> AICacheManager progress key -> Stage 1 understand_request (understand_stage.py, domain resolution, no LLM) -> get_active_ai_provider(user) -> token-limit check (MeteredProvider) -> attachment_stage -> ActionNoticeProvider wrap -> export follow-up (export_stage) -> agent_stage (Ask/Agent mode) -> query-engine direct answer (try_direct_answer) -> verified data fetch -> orchestrator branch (orchestrator_stage.py, off by default) -> run_default_pipeline (chat_pipeline/): Understand -> Retrieve -> Reason -> Tool -> Validate -> Respond, with investigator escalation (chat_pipeline/investigate.py).

3) Provider/model selection — ai/integrations/ai_provider/factory.py::get_active_ai_provider: reads AISetting.get('ai_enabled'/'ai_provider', user=...) (per-user BYOK falls back to global), instantiates from AVAILABLE_AI_PROVIDERS {ollama, openai, claude, gemini, azure} via cls.from_settings(user=user). Provider classes in ai/integrations/*_provider/.

4) Tool execution — generation_pipeline.py::initial_generate passes get_registered_tool_schemas(domain=...) when provider.supports_tools; tool stage = chat_pipeline/tool.py -> ai_chat_loop.py::run_tool_investigation_loop (bounded iterations). WealthFlow finance tools are NOT in ai/: they live in core/ai_pack/ (tools/defs_scenario.py, defs_whatif.py, actions/, executors/, providers/) and plug in via settings.AI_PACKS=["core.ai_pack"] (wealthflow/settings.py:141) -> ai/packs/__init__.py imports core/ai_pack/pack.py::register(reg), which adds tool_defs, action_handlers, validators, agents, url_modules. ai/ never imports core; host hooks (sysadmin/audit/currency) are AI_* functions in core/ai_pack/host.py.

5) Response — response_finalizer.py::finalize_success: sanitizes content, saves AIMessage(role=assistant, tool_calls, token counts), attaches action blocks/images, appends export links, sets progress 'done', schedules knowledge extraction + memory update, returns JsonResponse {ok, conversation_id, user_message, message, sources, memory_since}. Error paths: build_provider_error_response / build_provider_disabled_response / build_token_limit_response (conversation_setup.py, generation_pipeline.py).

Conversation history: ai/models/ai_conversation.py + ai_message.py; window from AISetting 'ai_history_window' (default 10) assembled in generation_pipeline.py::build_context via ContextBuilderService (ai/services/context_builder_service.py).

To enable basic AI chat in another Django project: add the ai/ app to INSTALLED_APPS, include ai.urls, set AI_PACKS=[] (or your own pack), configure AISetting ai_enabled/ai_provider + credentials, and serve the frontend scripts (ai/static/ai/js/*) — no core/ imports needed.

Uncertainties: exact per-provider from_settings credential keys not traced; voice-stream path (/chat/voice/) shares the same view but I did not trace the streaming internals; investigator/workflow pipeline internals summarized from stage files, not every line read.

## Work done

## Files changed (exact state)
- none

## Verification
Not applicable: no files were changed.

## Not run / open issues
- Browser E2E, real model quality and anything not listed above as PASSED were not verified by this run.

Tokens (as reported by the provider): in 282358, out 2282
