"""Reading the model's raw text: thinking, JSON tool calls and the Coder <function=...> layout."""

import json

from ai.local_server.toolcalls import split_reply


def test_plain_answer_has_no_calls_or_reasoning():
    assert split_reply("Hello<|im_end|>") == ("Hello", "", [])


def test_thinking_block_is_separated():
    content, reasoning, calls = split_reply("<think>step one</think>The answer is 4.")
    assert (content, reasoning, calls) == ("The answer is 4.", "step one", [])


def test_only_closing_think_tag_when_the_template_opened_it():
    content, reasoning, _ = split_reply("reasoning here</think>final")
    assert (content, reasoning) == ("final", "reasoning here")


def test_json_tool_call():
    text = 'ok <tool_call>{"name": "read_file", "arguments": {"path": "a.py"}}</tool_call>'
    content, _, calls = split_reply(text)
    assert content == "ok" and calls[0]["type"] == "function" and calls[0]["id"].startswith("call_")
    assert calls[0]["function"]["name"] == "read_file" and json.loads(calls[0]["function"]["arguments"]) == {"path": "a.py"}


def test_function_parameter_layout_keeps_json_values_typed():
    text = "<tool_call><function=run><parameter=cmd>ls -la</parameter><parameter=n>3</parameter></function></tool_call>"
    _, _, calls = split_reply(text)
    assert json.loads(calls[0]["function"]["arguments"]) == {"cmd": "ls -la", "n": 3}


def test_broken_tool_call_is_dropped_not_raised():
    content, _, calls = split_reply("<tool_call>{not json</tool_call>text")
    assert calls == [] and content == "text"


def test_two_calls_in_one_reply():
    text = '<tool_call>{"name":"a","arguments":{}}</tool_call><tool_call>{"name":"b","arguments":{}}</tool_call>'
    assert [c["function"]["name"] for c in split_reply(text)[2]] == ["a", "b"]
