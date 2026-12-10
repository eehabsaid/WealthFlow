"""Turns the model's raw text into (answer, thinking, tool calls). Handles the two tool-call layouts used by Qwen models:
JSON inside <tool_call>, and the <function=name><parameter=key> layout of the Coder models."""

from __future__ import annotations

import json
import re
import uuid

THINK = re.compile(r"<think>(.*?)</think>", re.S)
CALL = re.compile(r"<tool_call>\s*(.*?)\s*</tool_call>", re.S)
FUNCTION = re.compile(r"<function=([^>\s]+)>(.*?)</function>", re.S)
PARAMETER = re.compile(r"<parameter=([^>\s]+)>\s*(.*?)\s*</parameter>", re.S)


def _value(text: str):
    try:
        return json.loads(text)
    except ValueError:
        return text


def _one(body: str) -> dict | None:
    function = FUNCTION.search(body)
    if function:
        args = {key: _value(val) for key, val in PARAMETER.findall(function.group(2))}
        return {"name": function.group(1), "arguments": args}
    try:
        data = json.loads(body)
    except ValueError:
        return None
    if isinstance(data, dict) and isinstance(data.get("name"), str):
        args = data.get("arguments", data.get("parameters", {}))
        return {"name": data["name"], "arguments": _value(args) if isinstance(args, str) else args}
    return None


def split_reply(text: str) -> tuple[str, str, list[dict]]:
    """Returns (content, reasoning, tool_calls) with tool_calls already in the OpenAI reply format."""
    reasoning = "\n".join(part.strip() for part in THINK.findall(text))
    text = THINK.sub("", text)
    if "</think>" in text:   # the template already opened the thinking block, so only the closing tag is in the reply
        head, text = text.split("</think>", 1)
        reasoning = (reasoning + "\n" + head).strip()
    calls = []
    for body in CALL.findall(text):
        parsed = _one(body)
        if parsed:
            calls.append({"id": "call_" + uuid.uuid4().hex[:24], "type": "function",
                          "function": {"name": parsed["name"], "arguments": json.dumps(parsed["arguments"], ensure_ascii=False)}})
    content = CALL.sub("", text).replace("<|im_end|>", "").strip()
    return content, reasoning.strip(), calls
