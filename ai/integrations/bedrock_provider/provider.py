"""WealthFlow AI provider for Amazon Bedrock Converse."""

from __future__ import annotations

import logging
import time
import urllib.parse
from typing import Any

from ai.integrations.ai_provider import BaseAIProvider
from ai.integrations.bedrock_provider.codec import (
    from_converse_response,
    to_converse_messages,
    to_converse_tools,
)
from ai.integrations.bedrock_provider.config import BedrockConfigMixin
from ai.integrations.bedrock_provider.validation import validate_bedrock_endpoint
from ai.integrations.http import make_json_http_request
from ai.services.credential_encryption import redact_secrets

logger = logging.getLogger(__name__)


class BedrockProvider(BedrockConfigMixin, BaseAIProvider):
    PROVIDER_NAME = "bedrock"
    supports_tools = False

    def __init__(
        self,
        api_key: str = "",
        model: str = "",
        region: str = "",
        endpoint: str = "",
        timeout: int = 60,
        max_tokens: int = 2048,
        supports_tools: bool = False,
        inference_config: dict | None = None,
        additional_model_request_fields: dict | None = None,
    ) -> None:
        self.api_key = api_key or ""
        self.model = (model or "").strip()
        self.region = (region or "").strip().lower()
        self.endpoint = (endpoint or "").strip()
        self.timeout = max(1, int(timeout))
        self.max_tokens = max(1, int(max_tokens))
        self.supports_tools = bool(supports_tools)
        self.inference_config = dict(inference_config or {})
        self.additional_model_request_fields = dict(
            additional_model_request_fields or {}
        )

    @property
    def capabilities(self) -> dict[str, Any]:
        return {"supports_tools": self.supports_tools, "model_specific": True}

    def _url(self) -> str:
        endpoint = validate_bedrock_endpoint(self.region, self.endpoint)
        if not self.model:
            raise ValueError("Enter a Bedrock model ID.")
        return f"{endpoint}/model/{urllib.parse.quote(self.model, safe='')}/converse"

    def _request(self, payload: dict) -> tuple[dict | None, str | None]:
        if not self.api_key:
            return None, "Bedrock API key is not configured."
        try:
            url = self._url()
        except ValueError as exc:
            return None, str(exc)
        data, status, error = make_json_http_request(
            url=url,
            method="POST",
            headers={"Authorization": f"Bearer {self.api_key}"},
            payload=payload,
            timeout=self.timeout,
            secrets=[self.api_key],
        )
        if error or status < 200 or status >= 300:
            return None, redact_secrets(
                str(error or f"Bedrock returned HTTP {status}."), [self.api_key]
            )
        if not isinstance(data, dict):
            return None, "Bedrock returned an invalid response."
        return data, None

    def generate(
        self, messages: list[dict[str, Any]], tools=None, **kwargs: Any
    ) -> dict[str, Any]:
        try:
            system, converse_messages = to_converse_messages(messages)
            max_tokens = int(kwargs.get("max_tokens") or self.max_tokens)
        except (TypeError, ValueError) as exc:
            return {
                "content": "",
                "tool_calls": None,
                "prompt_tokens": None,
                "completion_tokens": None,
                "error": f"Bedrock request configuration is invalid: {exc}",
            }
        if not converse_messages:
            return {
                "content": "",
                "tool_calls": None,
                "prompt_tokens": None,
                "completion_tokens": None,
                "error": "Bedrock requires at least one user or assistant message.",
            }
        payload: dict[str, Any] = {"messages": converse_messages}
        if system:
            payload["system"] = system
        inference = {"maxTokens": max_tokens, **self.inference_config}
        payload["inferenceConfig"] = inference
        if self.additional_model_request_fields:
            payload["additionalModelRequestFields"] = (
                self.additional_model_request_fields
            )
        if tools and self.supports_tools:
            payload["toolConfig"] = {"tools": to_converse_tools(tools)}
        data, error = self._request(payload)
        if error:
            return {
                "content": "",
                "tool_calls": None,
                "prompt_tokens": None,
                "completion_tokens": None,
                "error": error,
            }
        try:
            result = from_converse_response(data)
        except (AttributeError, KeyError, TypeError, ValueError) as exc:
            logger.warning("Bedrock response could not be decoded: %s", exc)
            return {
                "content": "",
                "tool_calls": None,
                "prompt_tokens": None,
                "completion_tokens": None,
                "error": "Bedrock returned an unexpected Converse response shape.",
            }
        if result["tool_calls"] and not self.supports_tools:
            return {
                "content": "",
                "tool_calls": None,
                "prompt_tokens": None,
                "completion_tokens": None,
                "error": "Bedrock returned tool use while native tool support is disabled for this model.",
            }
        result["error"] = None
        return result

    def check_connection(self) -> dict[str, Any]:
        start = time.perf_counter()
        probe = self.generate(
            [{"role": "user", "content": "Reply with OK."}], max_tokens=1
        )
        elapsed = int((time.perf_counter() - start) * 1000)
        error = probe.get("error")
        return {
            "reachable": not bool(error),
            "version": self.model or None,
            "error": error,
            "response_time_ms": elapsed,
        }

    def list_models(self) -> list[dict[str, Any]]:
        return [{"name": self.model, "model": self.model}] if self.model else []

    def check_model_available(self, model: str) -> bool:
        return bool(
            self.model
            and model
            and self.model == model
            and self.api_key
            and self.region
        )
