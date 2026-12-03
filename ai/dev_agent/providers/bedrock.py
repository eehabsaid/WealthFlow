"""Amazon Bedrock Converse adapter for the Coding Agent."""

from __future__ import annotations

import json
import re
import urllib.parse

from ai.dev_agent.providers.adapters import _Base
from ai.dev_agent.providers.base import NoToolSupport, ProviderError, Reply
from ai.integrations.bedrock_provider.codec import (
    from_converse_response,
    to_converse_messages,
    to_converse_tools,
)
from ai.integrations.bedrock_provider.validation import validate_bedrock_endpoint


class Bedrock(_Base):
    name = "bedrock"
    native_tools = False

    def __init__(
        self,
        model: str,
        base_url: str,
        api_key: str = "",
        timeout: int = 3600,
        max_output: int = 4096,
        context_window: int = 150000,
        region: str = "",
        inference_config: dict | None = None,
        additional_model_request_fields: dict | None = None,
        supports_tools: bool = False,
    ):
        super().__init__(model, base_url, api_key, timeout, max_output, context_window)
        self.region = region.strip().lower()
        self.inference_config = dict(inference_config or {})
        self.additional_model_request_fields = dict(
            additional_model_request_fields or {}
        )
        self.native_tools = bool(supports_tools)

    def request_meta(self) -> dict:
        return {
            **super().request_meta(),
            "api": "Converse",
            "region": self.region,
            "native_tools": self.native_tools,
            "inference_config_keys": sorted(self.inference_config),
            "additional_model_request_field_keys": sorted(
                self.additional_model_request_fields
            ),
        }

    def complete(self, system, messages, cancel=None, tools=None):
        self.cancel = cancel
        if not self.model:
            raise ProviderError("no Bedrock model ID is configured")
        try:
            endpoint = validate_bedrock_endpoint(self.region, self.base_url)
            system_blocks, converse_messages = to_converse_messages(messages)
        except ValueError as exc:
            raise ProviderError(str(exc)) from exc
        if system:
            system_blocks.insert(0, {"text": system})
        if not converse_messages:
            raise ProviderError(
                "Bedrock requires at least one user or assistant message"
            )

        body = {
            "messages": converse_messages,
            "inferenceConfig": {"maxTokens": self.max_output, **self.inference_config},
        }
        if system_blocks:
            body["system"] = system_blocks
        if self.additional_model_request_fields:
            body["additionalModelRequestFields"] = self.additional_model_request_fields
        if tools and self.native_tools:
            body["toolConfig"] = {"tools": to_converse_tools(tools)}

        url = f"{endpoint}/model/{urllib.parse.quote(self.model, safe='')}/converse"
        try:
            data = self._post(url, {"Authorization": f"Bearer {self.api_key}"}, body)
        except ProviderError as exc:
            unsupported = re.search(
                r"(?:tool|toolconfig).*(?:not supported|unsupported)|"
                r"(?:does not support|doesn't support).*(?:tool|toolconfig)",
                str(exc),
                re.I,
            )
            if tools and self.native_tools and unsupported:
                raise NoToolSupport(str(exc)) from exc
            raise

        try:
            result = from_converse_response(data)
            calls = [
                {
                    "id": call["id"],
                    "name": call["function"]["name"],
                    "args": json.loads(call["function"]["arguments"]),
                }
                for call in result["tool_calls"] or []
            ]
            if calls and not self.native_tools:
                raise ProviderError(
                    "Bedrock returned tool use while native tool support is disabled for this model"
                )
            return Reply(
                result["content"],
                {
                    "input_tokens": result["prompt_tokens"] or 0,
                    "output_tokens": result["completion_tokens"] or 0,
                },
                str(result["finish_reason"] or ""),
                {"model": self.model, "stop_reason": result["finish_reason"]},
                calls,
            )
        except (AttributeError, KeyError, TypeError, ValueError) as exc:
            raise ProviderError("unexpected Bedrock Converse reply shape") from exc
