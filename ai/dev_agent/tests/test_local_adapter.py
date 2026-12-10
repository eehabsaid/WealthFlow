"""The coding agent's Local provider: same wire format as OpenAI, key optional, listed everywhere providers are listed."""

from ai.dev_agent.providers import adapters
from ai.dev_agent.providers.registry import KEY_OPTIONAL, PROVIDERS
from ai.dev_agent.tests.test_native_adapters import HISTORY, TOOLS

REPLY = {"choices": [{"message": {"content": "", "tool_calls": [{"id": "o1", "function": {"name": "read_file", "arguments": '{"path": "q"}'}}]}, "finish_reason": "tool_calls"}],
         "usage": {"prompt_tokens": 4, "completion_tokens": 2}}


def capture(monkeypatch):
    sent = {}

    def post(url, headers, body, timeout, secrets=(), backoff=1.0, cancel=None):
        sent.update(url=url, headers=headers, body=body)
        return REPLY
    monkeypatch.setattr(adapters, "post_json", post)
    return sent


def test_local_is_registered_and_needs_no_key():
    assert PROVIDERS["local"] is adapters.Local and "local" in KEY_OPTIONAL


def test_local_without_key_sends_no_authorization_header(monkeypatch):
    sent = capture(monkeypatch)
    reply = adapters.Local("wf", "http://127.0.0.1:8000/v1", "").complete("sys", HISTORY, tools=TOOLS)
    assert sent["url"] == "http://127.0.0.1:8000/v1/chat/completions" and sent["headers"] == {}
    assert reply.tool_calls == [{"id": "o1", "name": "read_file", "args": {"path": "q"}}] and reply.usage == {"input_tokens": 4, "output_tokens": 2}


def test_local_with_key_sends_it_as_bearer(monkeypatch):
    sent = capture(monkeypatch)
    adapters.Local("wf", "http://127.0.0.1:8000/v1", "k1").complete("sys", HISTORY, tools=TOOLS)
    assert sent["headers"] == {"Authorization": "Bearer k1"}
    assert sent["body"]["messages"][2]["tool_calls"][0]["function"]["arguments"] == '{"path": "a.py"}'
