"""Saving and resuming a training run: a crash (WSL out of memory, a reboot) continues from the last saved step instead of starting again.
A saved step is only reused when it belongs to the SAME run: same examples and same settings (a fingerprint), never one left by an older run."""

from __future__ import annotations

import hashlib
import os
import re
import shutil

FINGERPRINT_FILE = "run_fingerprint.txt"
SETTINGS = ("max_seq_length", "epochs", "learning_rate", "batch_size", "grad_accum", "lora_rank", "lora_alpha", "enable_thinking", "initial_adapter_model")


def fingerprint(cfg: dict) -> str:
    """Identifies the run: the training file's bytes plus the settings that change what is learned."""
    digest = hashlib.sha1()
    with open(cfg["train_file"], "rb") as fh:
        digest.update(fh.read())
    digest.update(repr([cfg.get(key) for key in SETTINGS]).encode("utf-8"))
    return digest.hexdigest()


def _steps(folder: str) -> list[tuple[int, str]]:
    found = []
    for name in os.listdir(folder) if os.path.isdir(folder) else []:
        match = re.fullmatch(r"checkpoint-(\d+)", name)
        if match and os.path.isfile(os.path.join(folder, name, "trainer_state.json")):
            found.append((int(match.group(1)), os.path.join(folder, name)))
    return sorted(found)


def latest_checkpoint(folder: str, run_id: str, log=print) -> str | None:
    """The newest saved step of THIS run, or None. Steps left by another run are removed, and the folder is marked as belonging to this run."""
    marker = os.path.join(folder, FINGERPRINT_FILE)
    try:
        with open(marker, encoding="utf-8") as fh:
            same = fh.read().strip() == run_id
    except OSError:
        same = False
    steps = _steps(folder)
    if steps and not same:
        log(f"Saved steps of an older or different run found in {folder}: removed (they do not belong to this training).")
        for _, path in steps:
            shutil.rmtree(path, ignore_errors=True)
        steps = []
    os.makedirs(folder, exist_ok=True)
    with open(marker, "w", encoding="utf-8") as fh:
        fh.write(run_id)
    return steps[-1][1] if steps else None
