"""Persistence for AISettingsView.post() — see package docstring."""

from ai.models import AISetting
from ai.services.credential_encryption import encrypt_credential, is_masked


def persist_ai_settings(data, validated, user=None):
    AISetting.set("ai_enabled", "true" if validated["enabled"] else "false", user=user)
    AISetting.set(
        "ai_read_only", "true" if validated["read_only"] else "false", user=user
    )
    AISetting.set("ai_permission_tier", validated["permission_tier"], user=user)
    AISetting.set(
        "ai_multi_agent_enabled",
        "true" if validated["multi_agent_enabled"] else "false",
        user=user,
    )
    AISetting.set("ai_provider", validated["provider"], user=user)
    AISetting.set("ai_ollama_url", validated["ollama_url"], user=user)
    AISetting.set("ai_model", validated["model"], user=user)
    AISetting.set("ai_temperature", str(validated["temperature"]), user=user)
    AISetting.set("ai_context_size", str(validated["context_size"]), user=user)
    AISetting.set("ai_timeout", str(validated["timeout"]), user=user)
    AISetting.set("ai_system_prompt", validated["system_prompt"], user=user)
    AISetting.set("ai_max_tokens", str(validated["max_tokens"]), user=user)
    AISetting.set("ai_top_p", str(validated["top_p"]), user=user)
    AISetting.set("ai_top_k", str(validated["top_k"]), user=user)
    AISetting.set("ai_repeat_penalty", str(validated["repeat_penalty"]), user=user)
    AISetting.set("ai_seed", validated["seed"], user=user)
    AISetting.set("ai_keep_alive", validated["keep_alive"], user=user)
    AISetting.set("ai_history_window", str(validated["history_window"]), user=user)
    AISetting.set(
        "ai_context_token_budget", str(validated["context_token_budget"]), user=user
    )

    # Save provider specific non-secret fields.
    if "ai_openai_model" in data:
        AISetting.set(
            "ai_openai_model", str(data["ai_openai_model"] or "").strip(), user=user
        )
    if "ai_openai_base_url" in data:
        AISetting.set(
            "ai_openai_base_url",
            str(data["ai_openai_base_url"] or "").strip(),
            user=user,
        )
    if "ai_local_model" in data:
        AISetting.set(
            "ai_local_model", str(data["ai_local_model"] or "").strip(), user=user
        )
    if "ai_local_url" in data:
        AISetting.set(
            "ai_local_url", str(data["ai_local_url"] or "").strip(), user=user
        )
    if "ai_claude_model" in data:
        AISetting.set(
            "ai_claude_model", str(data["ai_claude_model"] or "").strip(), user=user
        )
    if "ai_gemini_model" in data:
        AISetting.set(
            "ai_gemini_model", str(data["ai_gemini_model"] or "").strip(), user=user
        )
    if "ai_azure_endpoint" in data:
        AISetting.set(
            "ai_azure_endpoint", str(data["ai_azure_endpoint"] or "").strip(), user=user
        )
    if "ai_azure_deployment" in data:
        AISetting.set(
            "ai_azure_deployment",
            str(data["ai_azure_deployment"] or "").strip(),
            user=user,
        )
    if "ai_azure_api_version" in data:
        AISetting.set(
            "ai_azure_api_version",
            str(data["ai_azure_api_version"] or "").strip(),
            user=user,
        )

    # Save secrets with Fernet encryption; masked submissions preserve ciphertext.
    secret_keys = (
        "ai_openai_api_key",
        "ai_claude_api_key",
        "ai_gemini_api_key",
        "ai_azure_api_key",
        "ai_local_api_key",
    )
    for sk in secret_keys:
        if sk in data:
            val = str(data[sk] or "").strip()
            if not val:
                AISetting.set(sk, "", user=user)
            elif is_masked(val):
                # Keep existing stored ciphertext untouched
                pass
            else:
                enc_val = encrypt_credential(val)
                AISetting.set(sk, enc_val, user=user)
