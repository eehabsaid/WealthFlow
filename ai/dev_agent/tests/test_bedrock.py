import pytest

from ai.dev_agent.providers import adapters
from ai.dev_agent.providers.base import NoToolSupport, ProviderError
from ai.dev_agent.providers.bedrock import Bedrock
from ai.dev_agent.providers.registry import build_provider
from ai.dev_agent.settings.store import Settings, SettingsError


def _provider(**options):
    return Bedrock(
        "vendor.model-v1",
        "https://bedrock-runtime.us-east-1.amazonaws.com",
        "bedrock-secret",
        region="us-east-1",
        **options,
    )


def _stub(monkeypatch, response=None, error=None):
    captured = {}

    def post(url, headers, body, timeout, secrets=(), backoff=1.0, cancel=None):
        captured.update(url=url, headers=headers, body=body)
        if error:
            raise error
        return response or {}

    monkeypatch.setattr(adapters, "post_json", post)
    return captured


def test_converse_adapter_maps_native_tools_and_token_usage(monkeypatch):
    sent = _stub(
        monkeypatch,
        {
            "output": {
                "message": {
                    "content": [
                        {"text": "working"},
                        {
                            "toolUse": {
                                "toolUseId": "call-1",
                                "name": "read_file",
                                "input": {"path": "a.py"},
                            }
                        },
                    ]
                }
            },
            "usage": {"inputTokens": 9, "outputTokens": 3},
            "stopReason": "tool_use",
        },
    )
    model = _provider(supports_tools=True, inference_config={"temperature": 0.2})
    reply = model.complete(
        "system prompt",
        [{"role": "user", "content": "inspect"}],
        tools=[
            {
                "name": "read_file",
                "description": "read",
                "parameters": {"type": "object"},
            }
        ],
    )
    assert sent["url"].endswith("/model/vendor.model-v1/converse")
    assert sent["headers"]["Authorization"] == "Bearer bedrock-secret"
    assert sent["body"]["toolConfig"]["tools"][0]["toolSpec"]["name"] == "read_file"
    assert sent["body"]["inferenceConfig"] == {"maxTokens": 4096, "temperature": 0.2}
    assert reply.tool_calls == [
        {"id": "call-1", "name": "read_file", "args": {"path": "a.py"}}
    ]
    assert reply.usage == {"input_tokens": 9, "output_tokens": 3}


def test_tool_support_is_opt_in_and_explicit_provider_error_falls_back(monkeypatch):
    sent = _stub(
        monkeypatch, {"output": {"message": {"content": [{"text": "answer"}]}}}
    )
    _provider().complete(
        "s", [{"role": "user", "content": "x"}], tools=[{"name": "read_file"}]
    )
    assert "toolConfig" not in sent["body"]

    _stub(
        monkeypatch,
        error=ProviderError("HTTP 400: this model does not support tool use"),
    )
    with pytest.raises(NoToolSupport):
        _provider(supports_tools=True).complete(
            "s", [{"role": "user", "content": "x"}], tools=[{"name": "read_file"}]
        )


def test_settings_validate_region_endpoint_and_inference_json(repo):
    settings = Settings(repo)
    settings.update(
        {
            "providers.bedrock.region": "us-east-1",
            "providers.bedrock.base_url": "https://bedrock-runtime.us-east-1.amazonaws.com",
            "providers.bedrock.inference_config": '{"topP": 0.7}',
        }
    )
    with pytest.raises(SettingsError, match="region must match"):
        settings.set(
            "providers.bedrock.base_url",
            "https://bedrock-runtime.eu-west-1.amazonaws.com",
        )
    with pytest.raises(SettingsError, match="valid JSON"):
        settings.set("providers.bedrock.inference_config", "not-json")


def test_registry_uses_bedrock_keyring_and_separate_provider_settings(repo):
    settings = Settings(repo)
    settings.update(
        {
            "provider": "bedrock",
            "model": "vendor.model-v1",
            "providers.bedrock.region": "us-east-1",
            "providers.bedrock.supports_tools": "true",
        }
    )

    class Store:
        def get(self, name):
            return "agent-only-secret" if name == "bedrock" else None

    provider = build_provider(settings.load(), Store())
    assert isinstance(provider, Bedrock)
    assert provider.api_key == "agent-only-secret" and provider.native_tools
    assert provider.region == "us-east-1"
