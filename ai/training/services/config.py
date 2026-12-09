"""Training and test settings: ai/training/profiles/next.json (edit that file; the training keys are required, the model-test keys are optional)."""

from __future__ import annotations

import json
import os
from dataclasses import MISSING, asdict, dataclass, fields

REPO_ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))


@dataclass
class TrainConfig:
    base_model_dir: str       # the ORIGINAL full-quality model folder (Hugging Face download)
    work_dir: str             # where data, the add-on and the finished model file are written (needs ~120 GB free)
    wsl_distro: str           # "" = the default WSL distribution
    min_traces: int           # fewer proven traces than this: no training
    min_free_gb: int
    wsl_memory_gb: int
    max_seq_length: int       # longest training example in tokens (longer ones are skipped and counted)
    lora_rank: int
    lora_alpha: int
    epochs: int
    learning_rate: float
    batch_size: int
    grad_accum: int
    enable_thinking: bool
    gguf_quant: str
    # Optional (these are the defaults)
    ollama_models_dir: str = "D:\\ollama\\models"   # used only when the test restarts Ollama and OLLAMA_MODELS is not set
    new_model: str = ""            # exact name for the newly trained model
    run_dir_override: str = ""     # optional profile-specific run directory
    out_dir_override: str = ""     # optional profile-specific trainer output directory
    checkpoint_dir_override: str = ""  # optional profile-specific trainer checkpoint directory
    initial_adapter_dir: str = ""  # optional trained PEFT adapter to continue from
    initial_adapter_model: str = ""  # expected source model name for initial_adapter_dir
    eval_per_category: int = 8     # frozen test: questions per category (all four languages, round-robin)
    eval_seed: int = 2026          # same seed = same test questions (while the data is the same)
    eval_min_gain_points: int = 5  # the new model must score at least this many percentage points higher
    eval_max_slower_percent: int = 20  # ... and its median answer time may be at most this much longer

    def as_dict(self) -> dict:
        values = asdict(self)
        for key in ("run_dir_override", "out_dir_override", "checkpoint_dir_override", "initial_adapter_dir", "initial_adapter_model"):
            if not values[key]:
                values.pop(key)
        return values


def load(path: str, **overrides) -> TrainConfig:
    with open(path, encoding="utf-8") as fh:
        raw = json.load(fh)
    wanted = {f.name for f in fields(TrainConfig)}
    required = {f.name for f in fields(TrainConfig) if f.default is MISSING}
    missing = sorted(required - set(raw))
    if missing:
        raise ValueError(f"{path} is missing: {', '.join(missing)}")
    raw = {k: v for k, v in raw.items() if k in wanted}
    raw.update({k: v for k, v in overrides.items() if v is not None})
    return TrainConfig(**raw)
