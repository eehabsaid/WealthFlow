"""Turns exported traces into training text with the MODEL'S OWN chat template, and finds the "assistant starts here" marker from that
template (no hardcoded markers), so only the assistant turns (tool calls and answers) are trained, never the system prompt, the user
question or the tool results."""

from __future__ import annotations

import json
import os

PROBE = "@@@"
TAIL = "@@END@@"
MIN_MARKER = 8   # a marker shorter than this would match by accident


def _render(tok, messages, enable_thinking, tools=None, generation=False):
    return tok.apply_chat_template(messages, tools=tools, tokenize=False, add_generation_prompt=generation, enable_thinking=enable_thinking)


def _common_prefix(a: str, b: str) -> str:
    n = 0
    while n < min(len(a), len(b)) and a[n] == b[n]:
        n += 1
    return a[:n]


def _sample(tok, enable_thinking):
    """A conversation shaped like a real training line (system, question, a tool call, its result, the answer) rendered by the template, and its assistant turn count."""
    call = {"id": "call_1", "type": "function", "function": {"name": "probe_tool", "arguments": {"x": 1}}}
    chat = [{"role": "system", "content": "S"}, {"role": "user", "content": PROBE}, {"role": "assistant", "content": "", "tool_calls": [call]},
            {"role": "tool", "tool_call_id": "call_1", "name": "probe_tool", "content": "R"}, {"role": "assistant", "content": TAIL}]
    tools = [{"type": "function", "function": {"name": "probe_tool", "description": "d", "parameters": {"type": "object", "properties": {}}}}]
    return _render(tok, chat, enable_thinking, tools), 2


def find_markers(tok, enable_thinking: bool) -> tuple[str, str]:
    """(user_marker, assistant_marker) read from the chat template; raises ValueError if the template does not behave as expected.
    The user marker is what starts EVERY user turn, read from the second user turn of a probe: with thinking on, the template puts a "Reasoning effort ..." system
    block in front of the first turn, which must not become part of the marker. The assistant marker is the longest start of the generation prompt that opens EVERY
    assistant turn of a real-shaped training line (a template may add a think block to some turns only, so the marker must not include it)."""
    ask = [{"role": "user", "content": PROBE}]
    plain = _render(tok, ask, enable_thinking)
    generation = _render(tok, ask, enable_thinking, generation=True)[len(plain):]
    sample, turns = _sample(tok, enable_thinking)
    sample_ids = _ids(tok, sample)   # a marker is matched in token ids: "<think>\n" is not found in "<think>\n\n</think>" (the two line breaks are ONE token there)
    assistant_marker = next((generation[:cut] for cut in range(len(generation), MIN_MARKER - 1, -1) if _count_ids(sample_ids, _ids(tok, generation[:cut])) == turns), "")
    two_turns = _render(tok, ask + [{"role": "assistant", "content": TAIL}, {"role": "user", "content": PROBE}], enable_thinking)
    between = two_turns.split(TAIL, 1)[1].split(PROBE, 1)[0] if TAIL in two_turns else ""
    closing = _render(tok, ask + [{"role": "assistant", "content": TAIL}], enable_thinking).split(TAIL, 1)[-1]   # what ends an assistant turn
    user_marker = between[len(closing):] if closing and between.startswith(closing) else between
    if not user_marker or not assistant_marker or two_turns.count(user_marker) != 2:
        raise ValueError(f"cannot find the user/assistant markers in the chat template (user={user_marker!r}, assistant={assistant_marker!r})")
    return user_marker, assistant_marker


def _ids(tok, text: str) -> list:
    return list(tok(text, add_special_tokens=False)["input_ids"])


def _count_ids(ids: list, pattern: list) -> int:
    """How often `pattern` occurs as a run inside `ids` (how train_on_responses_only looks for a marker: in token ids, not in text)."""
    found, i = 0, 0
    while pattern and (i := _index(ids, pattern[0], i)) >= 0:
        if ids[i:i + len(pattern)] == pattern:
            found, i = found + 1, i + len(pattern)
        else:
            i += 1
    return found


def _index(ids: list, first, start: int) -> int:
    try:
        return ids.index(first, start)
    except ValueError:
        return -1


def token_count(tok, text: str) -> int:
    return len(tok(text, add_special_tokens=False)["input_ids"])


def render_file(path: str, tok, max_len: int, enable_thinking: bool) -> tuple[list[str], dict]:
    """(texts that fit max_len tokens, stats). Lines that cannot be rendered or are too long are counted, never silently lost."""
    texts, stats, longest = [], {"lines": 0, "kept": 0, "too_long": 0, "unreadable": 0, "max_tokens": 0}, 0
    with open(path, encoding="utf-8") as fh:
        for line in fh:
            if not line.strip():
                continue
            stats["lines"] += 1
            try:
                item = json.loads(line)
                text = _render(tok, item["messages"], enable_thinking, item.get("tools") or None)
                size = token_count(tok, text)
            except (ValueError, KeyError, TypeError, IndexError):
                stats["unreadable"] += 1
                continue
            longest = max(longest, size)
            if size > max_len:
                stats["too_long"] += 1
                continue
            texts.append(text)
            stats["kept"] += 1
    stats["max_tokens"] = longest
    return texts, stats


def marker_coverage(tok, texts: list[str], marker: str) -> int:
    """How many rendered training texts contain the marker as token ids, the way the trainer looks for it (a text without the assistant marker would be fully masked)."""
    pattern = _ids(tok, marker)
    return sum(1 for text in texts if _count_ids(_ids(tok, text), pattern))


def write_stats(stats: dict, directory: str) -> str:
    path = os.path.join(directory, "render_stats.json")
    with open(path, "w", encoding="utf-8") as fh:
        json.dump(stats, fh, indent=4)
    return path
