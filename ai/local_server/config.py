"""Server settings file (JSON). Only `model_dir` is required; every other key has a default."""

from __future__ import annotations

import json
from dataclasses import MISSING, asdict, dataclass, fields


@dataclass
class ServerConfig:
    model_dir: str                  # Hugging Face folder of the model (the original or an already merged one), as seen from Linux/WSL
    adapter_dir: str = ""           # optional trained add-on (PEFT folder) loaded on top of model_dir
    served_name: str = "wealthflow-local"   # the model name clients use
    host: str = "127.0.0.1"
    port: int = 8000
    load_in_4bit: bool = True       # shrinks the model so it fits the graphics card memory
    enable_thinking: bool = False   # sent to the chat template; the reply's thinking is returned separately
    max_context: int = 32768        # prompts longer than this are refused with a clear error
    default_max_tokens: int = 2048
    idle_unload_s: int = 900        # frees the graphics card memory after this many idle seconds (0 = never)
    api_key: str = ""               # optional: clients must then send it as a Bearer token

    def as_dict(self) -> dict:
        return asdict(self)


def load(path: str) -> ServerConfig:
    with open(path, encoding="utf-8") as fh:
        raw = json.load(fh)
    known = {f.name for f in fields(ServerConfig)}
    unknown = sorted(set(raw) - known)
    if unknown:
        raise ValueError(f"{path}: unknown key(s): {', '.join(unknown)}")
    missing = sorted(f.name for f in fields(ServerConfig) if f.default is MISSING and f.name not in raw)
    if missing:
        raise ValueError(f"{path} is missing: {', '.join(missing)}")
    return ServerConfig(**raw)
