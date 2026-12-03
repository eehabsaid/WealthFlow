"""Bedrock-specific settings validation, serialization, and secure persistence."""

from __future__ import annotations

import json

from ai.integrations.bedrock_provider.validation import (
    json_object,
    validate_bedrock_endpoint,
)
from ai.models import AISetting
from ai.services.credential_encryption import (
    decrypt_credential,
    encrypt_credential,
    is_masked,
    mask_credential,
)

TEXT_FIELDS = (
    "ai_bedrock_model",
    "ai_bedrock_region",
    "ai_bedrock_endpoint",
    "ai_bedrock_inference_config",
    "ai_bedrock_additional_model_request_fields",
)
SECRET_FIELD = "ai_bedrock_api_key"
TOOLS_FIELD = "ai_bedrock_supports_tools"
JSON_FIELDS = (
    "ai_bedrock_inference_config",
    "ai_bedrock_additional_model_request_fields",
)


def build_bedrock_settings_payload(user=None, own_secret_only=False) -> dict:
    get = lambda key, default="": AISetting.get(key, default, user=user)
    if user is not None and own_secret_only:
        raw_key = (
            AISetting.objects.filter(owner=user, key=SECRET_FIELD)
            .values_list("value", flat=True)
            .first()
            or ""
        )
    else:
        raw_key = get(SECRET_FIELD)
    return {
        "ai_bedrock_model": get("ai_bedrock_model").strip(),
        "ai_bedrock_api_key": mask_credential(decrypt_credential(raw_key)),
        "ai_bedrock_is_configured": bool(decrypt_credential(raw_key)),
        "ai_bedrock_region": get("ai_bedrock_region").strip(),
        "ai_bedrock_endpoint": get("ai_bedrock_endpoint").strip(),
        "ai_bedrock_inference_config": get("ai_bedrock_inference_config").strip(),
        "ai_bedrock_additional_model_request_fields": get(
            "ai_bedrock_additional_model_request_fields"
        ).strip(),
        "ai_bedrock_supports_tools": get(TOOLS_FIELD, "false").strip().lower()
        in ("true", "1", "yes"),
    }


def validate_bedrock_settings(
    data: dict, user=None, provider: str | None = None, enabled: bool = False
) -> str | None:
    provider = (
        (
            provider
            or data.get("ai_provider")
            or AISetting.get("ai_provider", "ollama", user=user)
        )
        .strip()
        .lower()
    )
    if provider != "bedrock":
        return None
    try:
        region = str(
            data.get(
                "ai_bedrock_region", AISetting.get("ai_bedrock_region", "", user=user)
            )
            or ""
        ).strip()
        endpoint = str(
            data.get(
                "ai_bedrock_endpoint",
                AISetting.get("ai_bedrock_endpoint", "", user=user),
            )
            or ""
        ).strip()
        if region or endpoint:
            validate_bedrock_endpoint(region, endpoint)
        for field in JSON_FIELDS:
            value = data.get(field, AISetting.get(field, "", user=user))
            json_object(value, field.replace("ai_bedrock_", "").replace("_", " "))
        if enabled:
            if not region:
                raise ValueError(
                    "AWS region is required for an enabled Bedrock provider."
                )
            model = data.get("ai_bedrock_model") or AISetting.get(
                "ai_bedrock_model", "", user=user
            )
            if not str(model or "").strip():
                raise ValueError("Bedrock model ID is required.")
            key = str(data.get(SECRET_FIELD) or "").strip()
            if is_masked(key) or not key:
                key = AISetting.get(SECRET_FIELD, "", user=user)
            if not decrypt_credential(key):
                raise ValueError("Bedrock API key is required.")
    except ValueError as exc:
        return str(exc)
    return None


def persist_bedrock_settings(data: dict, user=None) -> None:
    for field in TEXT_FIELDS:
        if field in data:
            value = data[field]
            if field in JSON_FIELDS and isinstance(value, dict):
                value = json.dumps(value, ensure_ascii=False)
            AISetting.set(field, str(value or "").strip(), user=user)
    if TOOLS_FIELD in data:
        raw = data[TOOLS_FIELD]
        enabled = (
            raw
            if isinstance(raw, bool)
            else str(raw).strip().lower() in ("true", "1", "yes", "on")
        )
        AISetting.set(TOOLS_FIELD, "true" if enabled else "false", user=user)
    if SECRET_FIELD in data:
        value = str(data[SECRET_FIELD] or "").strip()
        if not value:
            AISetting.set(SECRET_FIELD, "", user=user)
        elif not is_masked(value):
            AISetting.set(SECRET_FIELD, encrypt_credential(value), user=user)


def build_bedrock_provider(data: dict, user=None):
    """Build a connection-test provider from submitted fields and stored fallbacks."""
    from ai.integrations.bedrock_provider.provider import BedrockProvider

    def value(field, stored_key=None):
        stored_key = stored_key or field
        return data.get(field, AISetting.get(stored_key, "", user=user))

    raw_key = str(data.get(SECRET_FIELD) or data.get("api_key") or "").strip()
    if is_masked(raw_key) or not raw_key:
        raw_key = AISetting.get(SECRET_FIELD, "", user=user)
    try:
        timeout = max(1, int(AISetting.get("ai_timeout", "60", user=user) or 60))
        max_tokens = max(
            1, int(AISetting.get("ai_max_tokens", "2048", user=user) or 2048)
        )
    except (TypeError, ValueError):
        timeout, max_tokens = 60, 2048
    return BedrockProvider(
        api_key=decrypt_credential(raw_key),
        model=str(data.get("model") or value("ai_bedrock_model") or "").strip(),
        region=str(value("ai_bedrock_region") or "").strip(),
        endpoint=str(value("ai_bedrock_endpoint") or "").strip(),
        timeout=timeout,
        max_tokens=max_tokens,
        supports_tools=str(value(TOOLS_FIELD, TOOLS_FIELD) or "").lower()
        in ("true", "1", "yes"),
        inference_config=json_object(
            value("ai_bedrock_inference_config"), "Inference configuration"
        ),
        additional_model_request_fields=json_object(
            value("ai_bedrock_additional_model_request_fields"),
            "Additional model request fields",
        ),
    )
