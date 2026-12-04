"""Final persistence and response assembly for AIChatView.

Pure code motion from the original ai_chat_core_views.py — same logic, same
order of operations, only relocated for file-size compliance.
"""

import json

from django.core.serializers.json import DjangoJSONEncoder
from django.http import JsonResponse
from django.utils import timezone

from ai.models.ai_message import AIMessage
from ai.services.exports import append_links, requested as detect_export_formats, formats_from_tool_calls
from ai.services.domain_scope import is_no_info
from ai.services.investigation.refusal import is_announcement, is_refusal
from ai.services.query_engine.lexicon import language
from ai.services.tools.defs import AI_TOOL_REGISTRY
from ai.views.ai_chat.response_sanitizer import strip_latex, strip_leaked_control_tokens


def json_safe(value):
    """Round-trip through JSON so Decimal / date / datetime / UUID / set values (tool results, agent
    steps) can never break the JSONField save or the response. Non-serialisable leftovers become str."""
    return json.loads(json.dumps(value, cls=DjangoJSONEncoder, default=str))


REFUSAL_MAX_CHARS = 700   # a longer answer is content, not a refusal


def is_non_answer(content: str) -> bool:
    """A refusal / no-information answer or an announcement ("Let me write it..."): no file is ever offered for it (a table answer is never one)."""
    text = str(content or "").strip()
    return is_no_info(text) or is_announcement(text) or (len(text) < REFUSAL_MAX_CHARS and "|" not in text and is_refusal(text, True))


def _is_instant_answer(executed_tool_calls) -> bool:
    """True when the reply is a query-engine instant answer (direct_answer flag), not a model answer."""
    for call in executed_tool_calls or []:
        if isinstance(call, dict) and call.get("direct_answer"):
            return True
    return False


def finalize_success(cache_mgr, progress_key, conversation, user_msg, user_text,
                      content_str, executed_tool_calls, sources, request, extra=None, export_target=None, offer_export=True):
    """Persist the assistant reply, extract knowledge, and build the response.

    When the user's message asks for a file (Excel / Word / PDF / ...), the saved answer ends with download links:
    to this answer, or to `export_target` (the earlier answer a bare "export it" follow-up refers to)."""
    # Save successful assistant response with full tool execution audit trail
    content_str = strip_leaked_control_tokens(content_str, set(AI_TOOL_REGISTRY.keys()))
    content_str = strip_latex(content_str)
    if not _is_instant_answer(executed_tool_calls):
        # Only the model's free-text answers are localized here (in code, never relying on the model).
        # Instant query-engine answers keep their Western-digit contract; the display layer localizes them.
        from ai.views.ai_chat.ai_chat_core_views.answer_digits import localize_answer

        content_str = localize_answer(content_str, language(user_text))
    executed_tool_calls = json_safe(executed_tool_calls or [])
    sources = json_safe(sources or [])
    meter = getattr(request, "_ai_token_meter", None)  # set by AIChatView; feeds the monthly token limit
    ai_msg = AIMessage.objects.create(
        conversation=conversation,
        role="assistant",
        content=content_str,
        sources=sources,
        tool_calls=executed_tool_calls,
        prompt_tokens=meter.prompt if meter else None,
        completion_tokens=meter.completion if meter else None,
    )

    from ai.services.actions import attach_blocks
    attach_blocks(request.user, user_msg.created_at, ai_msg)   # confirmation cards / charts made while answering belong to this answer
    from ai.services.image_generation import attach_generated_images

    attach_generated_images(request.user, user_msg.created_at, ai_msg)   # so do the images generate_image made

    export_formats = (detect_export_formats(user_text) or formats_from_tool_calls(executed_tool_calls)) if offer_export and not is_non_answer(content_str) else []
    if export_formats:
        target_id = export_target.id if export_target is not None else ai_msg.id
        ai_msg.content = append_links(ai_msg.content, target_id, export_formats, language(user_text))
        ai_msg.save(update_fields=["content"])

    # Mark progress as done with message_id now that it is saved in history
    cache_mgr.set(
        progress_key,
        {
            "status": "done",
            "message_id": ai_msg.id,
        },
        ttl_seconds=120.0,
    )

    # Extract and persist long-term knowledge from this conversation turn
    try:
        from ai.services.knowledge_engine import AIKnowledgeEngine
        AIKnowledgeEngine.extract_knowledge_from_conversation(
            user=request.user,
            user_query=user_text,
            ai_response=content_str,
        )
    except Exception:
        pass  # Knowledge extraction is non-critical — never fail a chat response

    try:
        # The model reviews this chat in the background and updates its own cross-chat memory (never delays the reply)
        from ai.services.memory import schedule_memory_update
        schedule_memory_update(request.user.id, conversation.id)
    except Exception:
        pass  # Memory is non-critical — never fail a chat response

    # Update conversation title if default
    if conversation.title in ("New Conversation", ""):
        conversation.title = user_text[:30] + ("..." if len(user_text) > 30 else "")
        conversation.save(update_fields=["title", "updated_at"])

    payload = {
        "ok": True,
        "conversation_id": conversation.id,
        "user_message": user_msg.to_dict(),
        "message": ai_msg.to_dict(),
        "sources": sources,
        "memory_since": (user_msg.created_at or timezone.now()).isoformat(),   # the page polls for notes saved after this moment ("Saved memory" chip)
    }
    if extra:
        payload.update(extra)  # e.g. {"pipeline": trace} when ai_pipeline_debug is on
    return JsonResponse(payload, encoder=DjangoJSONEncoder)
