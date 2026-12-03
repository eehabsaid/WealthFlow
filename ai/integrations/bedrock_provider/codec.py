"""Convert WealthFlow messages and tools to and from Bedrock Converse shapes."""

from __future__ import annotations

import json


def _image_block(image: dict) -> dict:
    mime = str(image.get("mime") or "").lower()
    image_format = mime.split("/", 1)[1] if "/" in mime else ""
    if image_format == "jpg":
        image_format = "jpeg"
    if image_format not in {"png", "jpeg", "gif", "webp"}:
        raise ValueError(f"Bedrock does not support image type {mime or 'unknown'}.")
    data = image.get("data")
    if not isinstance(data, str) or not data:
        raise ValueError("Bedrock image data is missing.")
    return {"image": {"format": image_format, "source": {"bytes": data}}}


def _function_call(call: dict) -> dict:
    function = call.get("function") or call
    arguments = function.get("arguments", function.get("input", {}))
    if isinstance(arguments, str):
        try:
            arguments = json.loads(arguments)
        except json.JSONDecodeError as exc:
            raise ValueError(
                f"Invalid arguments for tool {function.get('name', 'unknown')}."
            ) from exc
    if not isinstance(arguments, dict):
        raise ValueError(
            f"Tool arguments for {function.get('name', 'unknown')} must be an object."
        )
    return {
        "toolUseId": str(call.get("id") or call.get("toolUseId") or ""),
        "name": str(function.get("name") or ""),
        "input": arguments,
    }


def to_converse_messages(messages: list[dict]) -> tuple[list[dict], list[dict]]:
    system: list[dict] = []
    output: list[dict] = []

    def append(role: str, content: list[dict]) -> None:
        if output and output[-1]["role"] == role:
            output[-1]["content"].extend(content)
        else:
            output.append({"role": role, "content": content})

    for message in messages:
        role = str(message.get("role") or "user")
        content = str(message.get("content") or "")
        if role == "system":
            if content:
                system.append({"text": content})
            continue
        if role == "tool":
            append(
                "user",
                [
                    {
                        "toolResult": {
                            "toolUseId": str(message.get("tool_call_id") or ""),
                            "content": [{"text": content}],
                            "status": "success",
                        }
                    }
                ],
            )
            continue

        blocks = [{"text": content}] if content else []
        blocks.extend(_image_block(image) for image in message.get("images") or [])
        if role == "assistant":
            blocks.extend(
                {"toolUse": _function_call(call)}
                for call in message.get("tool_calls") or []
            )
        if blocks:
            append("assistant" if role == "assistant" else "user", blocks)
    return system, output


def to_converse_tools(tools: list[dict]) -> list[dict]:
    result = []
    for tool in tools:
        function = tool.get("function") or tool
        schema = function.get("parameters") or {"type": "object", "properties": {}}
        result.append(
            {
                "toolSpec": {
                    "name": function["name"],
                    "description": str(function.get("description") or ""),
                    "inputSchema": {"json": schema},
                }
            }
        )
    return result


def from_converse_response(data: dict) -> dict:
    message = data.get("output", {}).get("message", {})
    content = message.get("content", [])
    text = "".join(
        str(block.get("text") or "") for block in content if isinstance(block, dict)
    )
    calls = [
        {
            "id": block["toolUse"]["toolUseId"],
            "type": "function",
            "function": {
                "name": block["toolUse"]["name"],
                "arguments": json.dumps(
                    block["toolUse"].get("input") or {}, ensure_ascii=False
                ),
            },
        }
        for block in content
        if isinstance(block, dict) and isinstance(block.get("toolUse"), dict)
    ]
    usage = data.get("usage") or {}
    return {
        "content": text,
        "tool_calls": calls or None,
        "prompt_tokens": usage.get("inputTokens"),
        "completion_tokens": usage.get("outputTokens"),
        "finish_reason": data.get("stopReason"),
    }
