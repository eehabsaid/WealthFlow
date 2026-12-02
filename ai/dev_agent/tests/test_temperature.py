from unittest.mock import patch

from ai.dev_agent.providers.adapters import Ollama

MSGS = [{"role": "user", "content": "hi"}]


def _sent_options(tools):
    with patch.object(Ollama, "_post", return_value={"message": {"content": "ok"}}) as post:
        Ollama("m", "http://127.0.0.1:1", "", 5, 10, 100).complete("s", MSGS, tools=tools)
    return post.call_args.args[2]["options"]


def test_coding_agent_sends_the_code_temperature_with_and_without_tools():
    tools = [{"name": "read", "description": "d", "parameters": {"type": "object", "properties": {}}}]
    assert _sent_options(None)["temperature"] == 0.1
    assert _sent_options(tools)["temperature"] == 0.1


def test_request_meta_reports_the_temperature():
    assert Ollama("m", "http://127.0.0.1:1", "", 5, 10, 100).request_meta()["options"]["temperature"] == 0.1
