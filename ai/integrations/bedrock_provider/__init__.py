"""Shared, framework-independent Amazon Bedrock Converse helpers."""

from typing import TYPE_CHECKING

from ai.integrations.bedrock_provider.codec import (
    from_converse_response,
    to_converse_messages,
    to_converse_tools,
)
from ai.integrations.bedrock_provider.validation import (
    json_object,
    validate_bedrock_endpoint,
)

if TYPE_CHECKING:
    from ai.integrations.bedrock_provider.provider import BedrockProvider


def __getattr__(name: str):
    if name == "BedrockProvider":
        from ai.integrations.bedrock_provider.provider import BedrockProvider

        return BedrockProvider
    raise AttributeError(f"module {__name__!r} has no attribute {name!r}")


__all__ = [
    "BedrockProvider",
    "from_converse_response",
    "json_object",
    "to_converse_messages",
    "to_converse_tools",
    "validate_bedrock_endpoint",
]
