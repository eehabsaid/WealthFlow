"""Generation-option building for OllamaProvider.generate()."""

from __future__ import annotations

from typing import Any


def build_options(kwargs: dict[str, Any], user_options: dict[str, Any]) -> dict[str, Any]:
    """Merge call kwargs > per-user options > AISetting into Ollama's options dict."""
    from ai.models import AISetting
    from ai.utils.temperature_policy import temperature_for

    options: dict[str, Any] = {}
    try:
        options["num_gpu"] = int(kwargs.get("num_gpu") or user_options.get("num_gpu") or AISetting.get("ai_num_gpu", "999"))
    except (ValueError, TypeError):
        pass
    try:
        options["num_predict"] = int(kwargs.get("max_tokens") or user_options.get("max_tokens") or AISetting.get("ai_max_tokens", "2048"))
    except (ValueError, TypeError):
        pass
    try:
        asked = kwargs.get("temperature")   # 0 is a real value (deterministic YES/NO and one-word answers), not "unset"
        if asked is None:   # no purpose given: the "default" purpose follows the saved setting (blank -> the policy fallback)
            asked = temperature_for(None, user_options.get("temperature") or AISetting.get("ai_temperature", None))
        options["temperature"] = float(asked)
    except (ValueError, TypeError):
        pass
    try:
        options["num_ctx"] = int(kwargs.get("context_size") or user_options.get("context_size") or AISetting.get("ai_context_size", "4096"))
    except (ValueError, TypeError):
        pass
    try:
        top_k_val = kwargs.get("top_k") or user_options.get("top_k") or AISetting.get("ai_top_k", None)
        if top_k_val not in (None, ""):
            options["top_k"] = int(top_k_val)
    except (ValueError, TypeError):
        pass
    try:
        top_p_val = kwargs.get("top_p") or user_options.get("top_p") or AISetting.get("ai_top_p", None)
        if top_p_val not in (None, ""):
            options["top_p"] = float(top_p_val)
    except (ValueError, TypeError):
        pass
    try:
        repeat_penalty_val = kwargs.get("repeat_penalty") or user_options.get("repeat_penalty") or AISetting.get("ai_repeat_penalty", None)
        if repeat_penalty_val not in (None, ""):
            options["repeat_penalty"] = float(repeat_penalty_val)
    except (ValueError, TypeError):
        pass
    try:
        # ai_seed: blank means "no fixed seed" (non-deterministic) — the
        # normal case. Only set options["seed"] when a real value is
        # configured; an empty string must never reach int().
        seed_val = kwargs.get("seed") or user_options.get("seed") or AISetting.get("ai_seed", None)
        if seed_val not in (None, ""):
            options["seed"] = int(seed_val)
    except (ValueError, TypeError):
        pass
    return options
