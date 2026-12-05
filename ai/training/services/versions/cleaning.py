"""Keeps "figures from nowhere" out of training: an answer that states an amount nobody gave it, with no lookup and no code involved.

Such examples teach the model to quote a remembered (soon outdated) number instead of reading the data."""

from __future__ import annotations

import re

_FIGURE = re.compile(r"\d{1,3}(?:,\d{3})+(?:\.\d+)?|\d+\.\d\d")
_CODE = re.compile(r"`|\b[\w/]+\.(?:py|js|html|css|json|md)\b")


def _looked_up(messages: list) -> bool:
    return any(m.get("tool_calls") or m["role"] == "tool" or "TOOL RESULT" in str(m.get("content") or "")[:200] for m in messages)


def figure_from_nowhere(example: dict) -> bool:
    messages = example["messages"]
    if _looked_up(messages):
        return False
    asked = [str(m.get("content") or "") for m in messages if m["role"] == "user"]
    answer = str(messages[-1].get("content") or "")
    if not asked or _CODE.search(asked[-1]) or _CODE.search(answer):   # code explanations quote values from source, not data
        return False
    given = {figure.replace(",", "") for text in asked for figure in _FIGURE.findall(text)}
    return any(figure.replace(",", "") not in given for figure in _FIGURE.findall(answer))
