# Task 20261112-142824-explain-how-aimemorynote-in-ai
Goal: Explain how AIMemoryNote in ai/models/ai_memory.py is created and read back by the AI chat.
Status: ANSWERED

## Answer (no file changes were made)
AIMemoryNote (ai/models/ai_memory.py) is the AI's per-user long-term memory: a free-text reminder (title, body, optional always flag, optional source_conversation FK). It is created two ways, both through ai/services/memory/store.py::apply_edits(user, data, conversation_id), which validates ownership (only this user's note ids), cleans title (≤120) and body (≤700), creates AIMemoryNote(user=user) for new items or edits existing ones in place, and deletes a bounded overflow beyond MAX_NOTES=80 (oldest-updated first, 'always' notes last). (1) Background writer: after a chat turn, ai/services/memory/scheduler.py::schedule_memory_update starts a daemon thread (skipped under pytest) that calls ai/services/memory/writer.py::update_memory: it builds a prompt from the last 6 non-deleted user/assistant messages plus the user's current notes, asks the model (temperature 0, no tools) to answer JSON {"notes": [...], "delete": [...]}, parses it and passes it to apply_edits. (2) In-chat tools: ai/services/memory/commands.py exposes save_memory and forget_memory tools the chat model calls when the user asks to remember/forget; they also call apply_edits. Reading back: ai/services/memory/index.py::build_memory_block(user, query, token_limit) lists the user's notes and builds a prompt block — 'always' notes in full under half the budget, then a one-line index (#id [date] title) for the rest with an '(+N older notes: call read_memory...)' line, plus up to 2 best word-overlap matching note bodies; ai/services/memory/reader.py provides the read_memory tool to open specific note ids. The block is injected into the chat system prompt via ai/services/context_builder_service/prompt.py (build_memory_block) and the investigation prompt via build_memory_block_for_ui (token budget = a fifth of the user's ai_context_token_budget AISetting). Ownership is always enforced by filtering user=request.user / list_notes(user); tests are in core/tests/ai_pack/test_ai_memory.py.

## Work done

## Files changed (exact state)
- none

## Verification
Not applicable: no files were changed.

## Not run / open issues
- Browser E2E, real model quality and anything not listed above as PASSED were not verified by this run.

Tokens (as reported by the provider): in 64597, out 918
