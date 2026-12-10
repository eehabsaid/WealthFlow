"""One chat completion: chat template -> model.generate -> OpenAI-style reply."""

from __future__ import annotations

import json
import time
import uuid

from ai.local_server.toolcalls import split_reply


class RequestError(ValueError):
    """The request cannot be answered; the message is returned to the client."""


def _template_messages(messages: list[dict]) -> list[dict]:
    """The chat template wants tool-call arguments as objects, while OpenAI clients send them as JSON text."""
    out = []
    for msg in messages:
        msg = dict(msg)
        if msg.get("tool_calls"):
            fixed = []
            for call in msg["tool_calls"]:
                fn = dict(call.get("function") or {})
                if isinstance(fn.get("arguments"), str):
                    try:
                        fn["arguments"] = json.loads(fn["arguments"] or "{}")
                    except ValueError:
                        fn["arguments"] = {}
                fixed.append({**call, "function": fn})
            msg["tool_calls"] = fixed
        if msg.get("content") is None:
            msg["content"] = ""
        out.append(msg)
    return out


def complete(holder, body: dict) -> dict:
    messages = body.get("messages")
    if not isinstance(messages, list) or not messages:
        raise RequestError("'messages' must be a non-empty list")
    cfg = holder.cfg
    with holder.session() as (model, tokenizer):
        prompt_ids = tokenizer.apply_chat_template(
            _template_messages(messages), tools=body.get("tools") or None, add_generation_prompt=True,
            enable_thinking=cfg.enable_thinking, return_tensors="pt", return_dict=True)
        n_prompt = int(prompt_ids["input_ids"].shape[-1])
        if n_prompt > cfg.max_context:
            raise RequestError(f"prompt has {n_prompt} tokens, the server limit is {cfg.max_context}")
        max_new = int(body.get("max_completion_tokens") or body.get("max_tokens") or cfg.default_max_tokens)
        temperature = body.get("temperature")
        options = {"max_new_tokens": max(1, min(max_new, cfg.max_context - n_prompt)), "pad_token_id": tokenizer.eos_token_id}
        if temperature is not None and float(temperature) > 0:
            options.update(do_sample=True, temperature=float(temperature), top_p=float(body.get("top_p") or 1.0))
        else:
            options["do_sample"] = False
        inputs = {k: v.to(model.device) for k, v in prompt_ids.items()}
        output = model.generate(**inputs, **options)
        new_ids = output[0][n_prompt:]
        text = tokenizer.decode(new_ids, skip_special_tokens=False)
        n_new = int(new_ids.shape[-1])
    content, reasoning, calls = split_reply(text)
    message = {"role": "assistant", "content": content}
    if reasoning:
        message["reasoning_content"] = reasoning
    if calls:
        message["tool_calls"] = calls
    return {
        "id": "chatcmpl-" + uuid.uuid4().hex[:24], "object": "chat.completion", "created": int(time.time()), "model": cfg.served_name,
        "choices": [{"index": 0, "message": message, "finish_reason": "tool_calls" if calls else ("length" if n_new >= options["max_new_tokens"] else "stop")}],
        "usage": {"prompt_tokens": n_prompt, "completion_tokens": n_new, "total_tokens": n_prompt + n_new},
    }
