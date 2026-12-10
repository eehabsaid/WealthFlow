"""One chat completion with a fake model: reply shape, tool calls, limits, sampling."""

import json

import pytest

from ai.local_server.generate import RequestError, complete
from ai.local_server.tests.fake_model import FakeHolder


def ask(holder, **body):
    return complete(holder, {"messages": [{"role": "user", "content": "hello"}], **body})


def test_reply_has_the_openai_shape_and_usage():
    out = ask(FakeHolder("Four."))
    assert out["object"] == "chat.completion" and out["model"] == "wealthflow-local"
    assert out["choices"][0]["message"] == {"role": "assistant", "content": "Four."}
    assert out["choices"][0]["finish_reason"] == "stop"
    assert out["usage"]["completion_tokens"] == 3 and out["usage"]["total_tokens"] == out["usage"]["prompt_tokens"] + 3


def test_tool_call_reply():
    holder = FakeHolder('<tool_call>{"name": "get_balance", "arguments": {"month": "2026-12"}}</tool_call>')
    choice = ask(holder, tools=[{"type": "function", "function": {"name": "get_balance"}}])["choices"][0]
    assert choice["finish_reason"] == "tool_calls"
    call = choice["message"]["tool_calls"][0]["function"]
    assert call["name"] == "get_balance" and json.loads(call["arguments"]) == {"month": "2026-12"}
    assert holder.tokenizer.seen["tools"][0]["function"]["name"] == "get_balance"


def test_thinking_goes_to_reasoning_content():
    message = ask(FakeHolder("<think>hmm</think>ok"))["choices"][0]["message"]
    assert message["content"] == "ok" and message["reasoning_content"] == "hmm"


def test_tool_call_arguments_are_given_to_the_template_as_objects():
    holder = FakeHolder()
    history = [{"role": "user", "content": "x"},
               {"role": "assistant", "content": None, "tool_calls": [{"id": "1", "type": "function", "function": {"name": "f", "arguments": '{"a": 1}'}}]},
               {"role": "tool", "tool_call_id": "1", "content": "done"}]
    complete(holder, {"messages": history})
    sent = holder.tokenizer.seen["messages"]
    assert sent[1]["tool_calls"][0]["function"]["arguments"] == {"a": 1} and sent[1]["content"] == ""


def test_temperature_zero_is_greedy_and_positive_samples():
    holder = FakeHolder()
    ask(holder, temperature=0)
    assert holder.model.options["do_sample"] is False
    ask(holder, temperature=0.7, top_p=0.9)
    assert holder.model.options["do_sample"] is True and holder.model.options["temperature"] == 0.7


def test_max_tokens_is_capped_by_the_context_limit():
    holder = FakeHolder(max_context=100)
    ask(holder, max_tokens=5000)
    assert holder.model.options["max_new_tokens"] <= 100


def test_too_long_prompt_is_refused_clearly():
    with pytest.raises(RequestError, match="server limit"):
        complete(FakeHolder(max_context=3), {"messages": [{"role": "user", "content": "long long long"}]})


@pytest.mark.parametrize("body", [{}, {"messages": []}, {"messages": "x"}])
def test_bad_messages_are_refused(body):
    with pytest.raises(RequestError, match="messages"):
        complete(FakeHolder(), body)
