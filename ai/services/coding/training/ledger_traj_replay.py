"""Does a rebuilt conversation replay as the agent would read it (text protocol or native tool calls), and how did it end?

Native tool calling: every call names a real tool and is answered by its own `tool` message, and the conversation ends with a plain answer or the `submit_plan` call.
Text protocol: every assistant message is parsed by the agent's real reply parser; every tool call names a real tool and is answered by the matching
"TOOL RESULT <name>:" message; the conversation ends with `final` (or `plan`). A trajectory that does not replay is not an example."""

from __future__ import annotations

from ai.dev_agent.engine.protocol import parse_reply
from ai.dev_agent.tools import REGISTRY


def replay(messages: list[dict]) -> list[str]:
    """Why the conversation does not replay through the real protocol (empty list = it does)."""
    body = [m for m in messages if m["role"] != "system"]
    if any(m.get("tool_calls") for m in body):
        return _replay_native(body)
    problems = []
    for i, message in enumerate(body):
        if message["role"] != ("user", "assistant")[i % 2]:
            problems.append(f"message {i}: roles do not alternate")
            break
        if message["role"] != "assistant":
            continue
        action = parse_reply(message["content"])
        if action.kind == "invalid":
            problems.append(f"message {i}: not valid protocol JSON")
        elif action.kind == "tool":
            name = action.payload[0]
            if name not in REGISTRY:
                problems.append(f"message {i}: unknown tool {name}")
            following = body[i + 1]["content"] if i + 1 < len(body) else ""
            if not following.startswith(f"TOOL RESULT {name}:\n"):
                problems.append(f"message {i}: the next message is not the result of {name}")
        elif i != len(body) - 1:
            problems.append(f"message {i}: {action.kind} before the end")
    if not body or body[-1]["role"] != "assistant" or parse_reply(body[-1]["content"]).kind not in ("final", "plan"):
        problems.append("does not end with final or plan")
    return problems


def _replay_native(body: list[dict]) -> list[str]:
    if body[0]["role"] != "user":
        return ["does not start with the task"]
    waiting: list[dict] = []
    for i, message in enumerate(body[1:], 1):
        if message["role"] == "tool":
            if not waiting or waiting.pop(0)["id"] != message.get("tool_call_id"):
                return [f"message {i}: a result without its call"]
            continue
        if message["role"] != "assistant" or waiting:
            return [f"message {i}: unexpected {message['role']} message"]
        waiting = list(message.get("tool_calls") or [])
        unknown = [c["function"]["name"] for c in waiting if c["function"]["name"] not in REGISTRY]
        if unknown:
            return [f"message {i}: unknown tool {unknown[0]}"]
        if not waiting and i != len(body) - 1:
            return [f"message {i}: answered early"]
    if waiting and waiting[-1]["function"]["name"] == "submit_plan":   # the calls before it have their results
        waiting = waiting[:-1]
        return ["a call has no result"] if waiting else []
    answered = not waiting and body[-1]["role"] == "assistant" and str(body[-1].get("content") or "").strip()
    return [] if answered else ["does not end with an answer or a plan"]


def ending(messages: list[dict]) -> tuple[str, object]:
    """("plan", the plan) or ("final", the answer text) of a conversation that replays."""
    last = next(m for m in reversed(messages) if m["role"] == "assistant")
    for call in last.get("tool_calls") or []:
        if call["function"]["name"] == "submit_plan":
            return "plan", call["function"]["arguments"]
    action = parse_reply(last["content"])
    if action.kind in ("plan", "final"):
        return action.kind, action.payload
    return "final", str(last["content"]).strip()
