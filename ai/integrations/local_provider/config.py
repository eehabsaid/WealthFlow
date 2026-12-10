"""Config schema, from_settings and capabilities of LocalProvider (the PyTorch model server, OpenAI-compatible API)."""

from __future__ import annotations

from typing import TYPE_CHECKING, Any, Optional

from ai.services.credential_encryption import decrypt_credential

if TYPE_CHECKING:
    from ai.integrations.local_provider import LocalProvider

DEFAULT_LOCAL_URL = "http://127.0.0.1:8000/v1"


class LocalConfigMixin:
    @classmethod
    def from_settings(cls, user=None) -> Optional["LocalProvider"]:
        from ai.models import AISetting

        api_key = decrypt_credential(AISetting.get("ai_local_api_key", "", user=user).strip())
        model = AISetting.get("ai_local_model", "", user=user).strip()
        base_url = AISetting.get("ai_local_url", DEFAULT_LOCAL_URL, user=user).strip()
        try:
            timeout = int(AISetting.get("ai_timeout", "60", user=user))
        except (ValueError, TypeError):
            timeout = 60
        inst = cls(api_key=api_key, model=model, base_url=base_url, timeout=timeout)
        inst.user_options = {key: AISetting.get(f"ai_{key}", None, user=user) for key in ("temperature", "max_tokens", "top_p")}
        return inst

    @classmethod
    def get_config_schema(cls) -> dict[str, Any]:
        return {
            "key": cls.PROVIDER_NAME,
            "label_key": "ai_provider_local",
            "capabilities": {"supports_tools": True, "max_context_tokens": None},
            "fields": [
                {"name": "ai_local_url", "type": "url", "is_secret": False, "label_key": "ai_local_url",
                 "placeholder": DEFAULT_LOCAL_URL, "required": False},
                {"name": "ai_local_model", "type": "text", "is_secret": False, "label_key": "ai_model",
                 "placeholder": "e.g. wealthflow-local", "required": False},
                {"name": "ai_local_api_key", "type": "password", "is_secret": True, "label_key": "ai_local_api_key",
                 "required": False},
            ],
        }

    @property
    def capabilities(self) -> dict[str, Any]:
        return {"supports_tools": self.supports_tools, "max_context_tokens": None}
