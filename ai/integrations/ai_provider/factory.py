"""Provider registry and factory functions for AI provider instantiation."""

from __future__ import annotations

from typing import Any, Optional, Type

from ai.integrations.azure_openai_provider import AzureOpenAIProvider
from ai.integrations.bedrock_provider.provider import BedrockProvider
from ai.integrations.claude_provider import ClaudeProvider
from ai.integrations.gemini_provider import GeminiProvider
from ai.integrations.openai_provider import OpenAIProvider

from ai.integrations.ai_provider.base import BaseAIProvider
from ai.integrations.ai_provider.ollama_provider import OllamaProvider

AVAILABLE_AI_PROVIDERS: dict[str, Type[BaseAIProvider]] = {
    "ollama": OllamaProvider,
    "openai": OpenAIProvider,
    "claude": ClaudeProvider,
    "gemini": GeminiProvider,
    "azure": AzureOpenAIProvider,
    "bedrock": BedrockProvider,
}


def get_ai_provider(provider_key: str, **kwargs: Any) -> Optional[BaseAIProvider]:
    """
    Construct a provider instance given a provider key and configuration kwargs.
    Returns None if provider_key is unknown.
    """
    cls = AVAILABLE_AI_PROVIDERS.get((provider_key or "").strip().lower())
    if not cls:
        return None
    return cls(**kwargs)


def get_active_ai_provider(user=None) -> Optional[BaseAIProvider]:
    """
    Read AI settings from AISetting and instantiate the active provider via from_settings().
    Per-user BYOK: if `user` has their own ai_enabled/ai_provider/credentials, those are
    used; otherwise falls back to the platform-global config.
    Returns None if AI is disabled or provider key is unconfigured/unknown.
    Zero provider-specific branches exist in this factory.
    """
    from ai.models import AISetting

    enabled_str = AISetting.get("ai_enabled", "false", user=user).strip().lower()
    if enabled_str not in ("true", "1", "yes"):
        return None

    provider_key = AISetting.get("ai_provider", "ollama", user=user).strip().lower()
    cls = AVAILABLE_AI_PROVIDERS.get(provider_key)
    if not cls:
        return None
    return cls.from_settings(user=user)
