"""Settings schema and configured-provider construction for Amazon Bedrock."""

from __future__ import annotations

from typing import TYPE_CHECKING, Any, Optional

from ai.integrations.bedrock_provider.validation import json_object
from ai.services.credential_encryption import decrypt_credential

if TYPE_CHECKING:
    from ai.integrations.bedrock_provider.provider import BedrockProvider


class BedrockConfigMixin:
    @classmethod
    def from_settings(cls, user=None) -> Optional["BedrockProvider"]:
        from ai.models import AISetting

        get = lambda key, default="": AISetting.get(key, default, user=user)
        raw_key = get("ai_bedrock_api_key").strip()
        try:
            timeout = max(1, int(get("ai_timeout", "60")))
            max_tokens = max(1, int(get("ai_max_tokens", "2048")))
        except (TypeError, ValueError):
            timeout, max_tokens = 60, 2048
        return cls(
            api_key=decrypt_credential(raw_key),
            model=get("ai_bedrock_model").strip(),
            region=get("ai_bedrock_region").strip(),
            endpoint=get("ai_bedrock_endpoint").strip(),
            timeout=timeout,
            max_tokens=max_tokens,
            supports_tools=get("ai_bedrock_supports_tools", "false").strip().lower()
            in ("true", "1", "yes"),
            inference_config=json_object(
                get("ai_bedrock_inference_config"), "Inference configuration"
            ),
            additional_model_request_fields=json_object(
                get("ai_bedrock_additional_model_request_fields"),
                "Additional model request fields",
            ),
        )

    @classmethod
    def get_config_schema(cls) -> dict[str, Any]:
        fields = [
            (
                "ai_bedrock_api_key",
                "password",
                "ai_bedrock_api_key",
                "Bedrock API key (Bearer)",
            ),
            (
                "ai_bedrock_region",
                "text",
                "ai_bedrock_region",
                "AWS region, e.g. us-east-1",
            ),
            (
                "ai_bedrock_endpoint",
                "text",
                "ai_bedrock_endpoint",
                "Optional HTTPS runtime endpoint",
            ),
            (
                "ai_bedrock_inference_config",
                "textarea",
                "ai_bedrock_inference_config",
                "Optional Converse inferenceConfig JSON",
            ),
            (
                "ai_bedrock_additional_model_request_fields",
                "textarea",
                "ai_bedrock_additional_model_request_fields",
                "Optional model-specific request fields JSON",
            ),
            (
                "ai_bedrock_supports_tools",
                "checkbox",
                "ai_bedrock_supports_tools",
                "Enable native tool use only for compatible models",
            ),
        ]
        return {
            "key": cls.PROVIDER_NAME,
            "label_key": "ai_provider_bedrock",
            "capabilities": {"supports_tools": False, "model_specific": True},
            "fields": [
                {
                    "name": name,
                    "type": field_type,
                    "is_secret": field_type == "password",
                    "label_key": label,
                    "placeholder": placeholder,
                    "required": False,
                }
                for name, field_type, label, placeholder in fields
            ],
        }
