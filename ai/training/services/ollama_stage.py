"""Registers the trained GGUF and vision projector under a NEW Ollama name.

The chat template and every setting (including the 150k context) come from the original model. Nothing is switched automatically.
"""

from __future__ import annotations

import os
import subprocess
from typing import Callable, Sequence


# Every layer stays on the GPU; what does not fit in VRAM goes to shared GPU memory (NVIDIA "Prefer Sysmem Fallback"), not to the CPU.
NUM_GPU_LINE = "PARAMETER num_gpu 99"


def rewrite_modelfile(text: str, gguf_paths: Sequence[str] | str, mmproj_path: str) -> str:
    """Replace inherited model layers with the exported GGUF shards and vision projector."""
    if isinstance(gguf_paths, str):
        gguf_paths = [gguf_paths]
    if not gguf_paths:
        raise ValueError("at least one model GGUF is required")
    if not mmproj_path:
        raise ValueError("a vision projector GGUF is required")
    layers = [f"FROM {path}" for path in (*gguf_paths, mmproj_path)]
    out, in_block, wrote = [], False, False
    for line in text.splitlines():
        if not in_block and line.split()[:2] == ["PARAMETER", "num_gpu"]:
            continue   # replaced by NUM_GPU_LINE below
        if not in_block and line.startswith("FROM "):
            if not wrote:
                out.extend(layers)
                wrote = True
            continue
        if line.count('"""') % 2 == 1:
            in_block = not in_block
        out.append(line)
    if not wrote:
        out[0:0] = layers
    out.append(NUM_GPU_LINE)
    return "\n".join(out) + "\n"


def register(
    current_model: str,
    gguf_paths: Sequence[str] | str,
    mmproj_path: str,
    name: str,
    work_dir: str,
    log: Callable[[str], None],
) -> bool:
    if isinstance(gguf_paths, str):
        gguf_paths = [gguf_paths]
    missing = [path for path in (*gguf_paths, mmproj_path) if not os.path.isfile(path)]
    if not gguf_paths:
        missing.append("model GGUF")
    if not mmproj_path:
        missing.append("vision projector GGUF")
    if missing:
        log(f"Cannot register {name}: exported model/projector files are missing: {', '.join(missing)}")
        return False

    listed = subprocess.run(["ollama", "list"], capture_output=True, timeout=120)
    if listed.returncode != 0:
        log(f"Cannot verify that {name} is new: {listed.stderr.decode('utf-8', 'replace')[:200]}")
        return False
    list_lines = [line.split() for line in listed.stdout.decode("utf-8", "replace").splitlines() if line.split()]
    if not list_lines or list_lines[0][0].upper() != "NAME":
        log(f"Cannot verify that {name} is new: Ollama returned an unexpected model list.")
        return False
    existing_names = {line[0] for line in list_lines[1:]}
    if name in existing_names:
        log(f"Cannot register {name}: that Ollama model already exists, so it was left unchanged.")
        return False

    shown = subprocess.run(["ollama", "show", current_model, "--modelfile"], capture_output=True, timeout=120)
    if shown.returncode != 0:
        log(f"Cannot read the Modelfile of {current_model}: {shown.stderr.decode('utf-8', 'replace')[:200]}")
        return False
    path = os.path.join(work_dir, "Modelfile.new")
    with open(path, "w", encoding="utf-8") as fh:
        fh.write(rewrite_modelfile(shown.stdout.decode("utf-8", "replace"), gguf_paths, mmproj_path))
    made = subprocess.run(["ollama", "create", name, "-f", path], capture_output=True, timeout=7200)
    log((made.stdout + made.stderr).decode("utf-8", "replace").strip()[-300:])
    if made.returncode != 0:
        return False
    check_num_gpu(name, log)
    return True


def check_num_gpu(name: str, log: Callable[[str], None]) -> None:
    """Says whether the new model really has the GPU setting, so a missing one is seen at once and not when answers are slow."""
    try:
        shown = subprocess.run(["ollama", "show", name, "--modelfile"], capture_output=True, timeout=120)
        lines = shown.stdout.decode("utf-8", "replace").splitlines() if shown.returncode == 0 else []
    except (OSError, subprocess.SubprocessError):
        lines = []
    if any(line.split() == NUM_GPU_LINE.split() for line in lines):
        log(f"Checked: '{name}' has '{NUM_GPU_LINE}'.")
    else:
        log(f"WARNING: could not confirm '{NUM_GPU_LINE}' in '{name}'. Check with: ollama show {name} --modelfile")
