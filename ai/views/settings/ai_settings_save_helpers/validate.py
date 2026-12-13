"""Validation for AISettingsView.post() — see package docstring."""

from django.http import JsonResponse

from ai.constants import AI_HISTORY_WINDOW_MAX
from ai.integrations.ai_provider import AVAILABLE_AI_PROVIDERS
from ai.services.ai_defaults import DEFAULT_OLLAMA_MODEL
from ai.services.tools.permissions import resolve_tier_and_read_only_from_post


def validate_ai_settings_post_data(data):
    """Returns (validated_dict, error_response). error_response is a
    JsonResponse (400) if validation failed, in which case validated_dict
    is None."""
    provider = str(data.get("ai_provider", "ollama")).strip().lower()
    if provider not in AVAILABLE_AI_PROVIDERS:
        return None, JsonResponse(
            {
                "error": f"Invalid provider '{provider}'. Must be one of {list(AVAILABLE_AI_PROVIDERS.keys())}"
            },
            status=400,
        )

    try:
        temperature = float(data.get("ai_temperature", 0.2))
        if not (0.0 <= temperature <= 2.0):
            raise ValueError()
    except (ValueError, TypeError):
        return None, JsonResponse(
            {"error": "ai_temperature must be a float between 0.0 and 2.0"}, status=400
        )

    try:
        context_size = int(data.get("ai_context_size", 4096))
        if context_size <= 0:
            raise ValueError()
    except (ValueError, TypeError):
        return None, JsonResponse(
            {"error": "ai_context_size must be a positive integer"}, status=400
        )

    try:
        timeout = int(data.get("ai_timeout", 15))
        if timeout <= 0:
            raise ValueError()
    except (ValueError, TypeError):
        return None, JsonResponse(
            {"error": "ai_timeout must be a positive integer"}, status=400
        )

    try:
        max_tokens = int(data.get("ai_max_tokens", 2048))
        if max_tokens <= 0:
            raise ValueError()
    except (ValueError, TypeError):
        return None, JsonResponse(
            {"error": "ai_max_tokens must be a positive integer"}, status=400
        )

    try:
        top_p = float(data.get("ai_top_p", 0.9))
        if not (0.0 <= top_p <= 1.0):
            raise ValueError()
    except (ValueError, TypeError):
        return None, JsonResponse(
            {"error": "ai_top_p must be a float between 0.0 and 1.0"}, status=400
        )

    try:
        top_k = int(data.get("ai_top_k", 40))
        if top_k <= 0:
            raise ValueError()
    except (ValueError, TypeError):
        return None, JsonResponse(
            {"error": "ai_top_k must be a positive integer"}, status=400
        )

    try:
        repeat_penalty = float(data.get("ai_repeat_penalty", 1.1))
        if repeat_penalty <= 0:
            raise ValueError()
    except (ValueError, TypeError):
        return None, JsonResponse(
            {"error": "ai_repeat_penalty must be a positive number"}, status=400
        )

    try:
        history_window = int(data.get("ai_history_window", 10))
        if history_window <= 0 or history_window > AI_HISTORY_WINDOW_MAX:
            raise ValueError()
    except (ValueError, TypeError):
        return None, JsonResponse(
            {
                "error": f"ai_history_window must be an integer between 1 and {AI_HISTORY_WINDOW_MAX}"
            },
            status=400,
        )

    try:
        context_token_budget = int(data.get("ai_context_token_budget", 2048))
        if context_token_budget <= 0:
            raise ValueError()
    except (ValueError, TypeError):
        return None, JsonResponse(
            {"error": "ai_context_token_budget must be a positive integer"}, status=400
        )

    enabled = bool(data.get("ai_enabled", False))

    # backlog item 7: explicit read/execute/modify tier, kept consistent with
    # the legacy ai_read_only boolean — see permissions.py module docstring.
    permission_tier, read_only, tier_error = resolve_tier_and_read_only_from_post(data)
    if tier_error:
        return None, JsonResponse({"error": tier_error}, status=400)

    multi_agent_enabled = bool(data.get("ai_multi_agent_enabled", False))
    ollama_url = str(data.get("ai_ollama_url", "http://localhost:11434")).strip()
    model = str(data.get("ai_model", DEFAULT_OLLAMA_MODEL)).strip()
    system_prompt = str(
        data.get("ai_system_prompt", "You are a helpful financial advisor assistant.")
    ).strip()
    seed = str(data.get("ai_seed", "")).strip()
    keep_alive = str(data.get("ai_keep_alive", "5m")).strip()

    validated = {
        "provider": provider,
        "temperature": temperature,
        "context_size": context_size,
        "timeout": timeout,
        "max_tokens": max_tokens,
        "top_p": top_p,
        "top_k": top_k,
        "repeat_penalty": repeat_penalty,
        "history_window": history_window,
        "context_token_budget": context_token_budget,
        "enabled": enabled,
        "read_only": read_only,
        "permission_tier": permission_tier,
        "multi_agent_enabled": multi_agent_enabled,
        "ollama_url": ollama_url,
        "model": model,
        "system_prompt": system_prompt,
        "seed": seed,
        "keep_alive": keep_alive,
    }
    return validated, None
