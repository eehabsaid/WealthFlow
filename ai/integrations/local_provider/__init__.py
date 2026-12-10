"""
Local provider: talks to the PyTorch model server (ai/local_server) or any other OpenAI-compatible server on your own machine.

The API key is optional (the server only asks for one when its settings file has `api_key`).
Split into a package (200-line rule): config.py holds from_settings / schema; the HTTP calls stay here so tests can patch
"ai.integrations.local_provider.make_json_http_request".
"""

from __future__ import annotations

import logging
import time
from typing import Any

from ai.integrations.ai_provider.base import BaseAIProvider
from ai.integrations.http import make_json_http_request
from ai.integrations.local_provider.config import DEFAULT_LOCAL_URL, LocalConfigMixin
from ai.services.credential_encryption import redact_secrets
from ai.utils.temperature_policy import temperature_for

logger = logging.getLogger(__name__)


def _failed(error: str) -> dict[str, Any]:
    return {"content": "", "tool_calls": None, "prompt_tokens": None, "completion_tokens": None, "error": error}


class LocalProvider(LocalConfigMixin, BaseAIProvider):
    PROVIDER_NAME = "local"
    supports_tools: bool = True

    def __init__(self, api_key: str = "", model: str = "", base_url: str = DEFAULT_LOCAL_URL, timeout: int = 15) -> None:
        self.api_key = api_key or ""
        self.model = model or ""
        self.base_url = (base_url or DEFAULT_LOCAL_URL).rstrip("/")
        self.timeout = max(1, int(timeout))
        self.user_options: dict[str, Any] = {}

    def _headers(self) -> dict[str, str]:
        return {"Authorization": f"Bearer {self.api_key}"} if self.api_key else {}

    def _get(self, path: str, timeout: int) -> tuple[Any, str | None]:
        data, _status, err = make_json_http_request(
            url=f"{self.base_url}{path}", method="GET", headers=self._headers(), timeout=timeout, secrets=[self.api_key])
        return data, (redact_secrets(err, [self.api_key]) if err else None)

    def _payload(self, messages: list[dict[str, Any]], tools: list[dict[str, Any]] | None, model_name: str, kwargs: dict[str, Any]) -> dict[str, Any]:
        payload: dict[str, Any] = {"model": model_name, "messages": messages, "stream": False}
        if tools:
            payload["tools"] = tools
        asked = kwargs.get("temperature")   # 0 is a real value, not "unset"
        if asked is None:
            asked = temperature_for(None, self.user_options.get("temperature"))
        try:
            payload["temperature"] = float(asked)
        except (ValueError, TypeError):
            pass
        for field, source in (("max_tokens", "max_tokens"), ("top_p", "top_p")):
            value = kwargs.get(source) or self.user_options.get(source)
            try:
                if value not in (None, ""):
                    payload[field] = int(value) if field == "max_tokens" else float(value)
            except (ValueError, TypeError):
                pass
        return payload

    def generate(self, messages: list[dict[str, Any]], tools: list[dict[str, Any]] | None = None, **kwargs: Any) -> dict[str, Any]:
        model_name = str(kwargs.get("model") or self.model or "").strip()
        if not model_name:
            return _failed("Local model name is unconfigured.")
        timeout = int(kwargs.get("timeout") or max(self.timeout, 600))   # a local model can need minutes (first load, long prompts)
        data, _status, err = make_json_http_request(
            url=f"{self.base_url}/chat/completions", method="POST", headers=self._headers(),
            payload=self._payload(messages, tools, model_name, kwargs), timeout=timeout, secrets=[self.api_key])
        if err:
            return _failed(redact_secrets(err, [self.api_key]))
        if not isinstance(data, dict):
            return _failed("Invalid response format from the local model server.")
        choices = data.get("choices")
        choice = choices[0] if isinstance(choices, list) and choices and isinstance(choices[0], dict) else {}
        msg = choice.get("message") if isinstance(choice.get("message"), dict) else {}
        usage = data.get("usage") if isinstance(data.get("usage"), dict) else {}
        return {
            "content": str(msg.get("content") or "").strip(),
            "tool_calls": msg.get("tool_calls") or None,
            "prompt_tokens": usage.get("prompt_tokens"),
            "completion_tokens": usage.get("completion_tokens"),
            "error": None,
            "done_reason": choice.get("finish_reason"),
        }

    def check_connection(self) -> dict[str, Any]:
        start = time.perf_counter()
        _data, err = self._get("/models", self.timeout)
        elapsed = int((time.perf_counter() - start) * 1000)
        if err:
            return {"reachable": False, "version": None, "error": err, "response_time_ms": elapsed}
        return {"reachable": True, "version": "v1", "error": None, "response_time_ms": elapsed}

    def list_models(self) -> list[dict[str, Any]]:
        data, err = self._get("/models", self.timeout)
        items = data.get("data") if not err and isinstance(data, dict) else None
        names = [str(item.get("id", "")).strip() for item in items or [] if isinstance(item, dict)]
        return [{"name": name, "model": name} for name in names if name]

    def check_model_available(self, model: str) -> bool:
        target = (model or self.model or "").strip().lower()
        if not target:
            return False
        models = self.list_models()
        return any(m["name"].lower() == target for m in models) if models else False
