"""Which versions exist on this PC. A version is a run folder: run-wealthflow (1), run-wealthflow-v2, run-wealthflow-v3, ..."""

from __future__ import annotations

import json
import os
import re
from dataclasses import dataclass

from ai.training.services.config import load as load_config

SETTINGS_PATH = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))), "profiles", "next.json")
REGISTERED = "registered.txt"


@dataclass
class Run:
    number: int
    path: str
    model: str

    @property
    def adapter(self) -> str:
        return os.path.join(self.path, "out", "adapter")

    @property
    def train_file(self) -> str:
        return os.path.join(self.path, "train.jsonl")


def load_settings(path: str = SETTINGS_PATH) -> dict:
    with open(path, encoding="utf-8") as fh:
        return json.load(fh)


def version_dir(settings: dict) -> str:
    """Approved examples and test reports: outside the repo, because they hold real questions and figures."""
    return os.path.join(settings["work_dir"], "wealthflow_versions")


def finished_runs(settings: dict) -> list[Run]:
    """Every completely trained version, oldest first."""
    work, found = settings["work_dir"], []
    pattern = re.compile(re.escape(settings["run_prefix"]) + r"(?:-v(\d+))?")
    for name in os.listdir(work) if os.path.isdir(work) else []:
        match = pattern.fullmatch(name)
        path = os.path.join(work, name)
        needed = ("run_config.json", "train.jsonl", os.path.join("out", "result.json"), os.path.join("out", "adapter"))
        if not match or not all(os.path.exists(os.path.join(path, item)) for item in needed):
            continue
        with open(os.path.join(path, "run_config.json"), encoding="utf-8") as fh:
            model = json.load(fh).get("new_model", "")
        if model:
            found.append(Run(int(match.group(1) or 1), path, model))
    return sorted(found, key=lambda run: run.number)


def source_run(runs: list[Run], current_model: str) -> Run:
    """The version to continue from: the one selected in Settings, so a version you did not accept is never built on."""
    matches = [run for run in runs if run.model == current_model]
    if not matches:
        known = ", ".join(sorted({run.model for run in runs})) or "none"
        raise ValueError(f"The model in Settings > AI Advisor is '{current_model}', which has no finished training folder here. "
                         f"Select one of these and run again: {known}.")
    return matches[-1]


def unregistered(runs: list[Run], source: Run) -> Run | None:
    """A newer version that finished training but never reached Ollama (so it only needs registering)."""
    newest = runs[-1]
    if newest.number <= max(source.number, 2) or os.path.isfile(os.path.join(newest.path, REGISTERED)):
        return None
    return newest


def new_config(settings: dict, runs: list[Run], source: Run, number: int | None = None):
    number = number or max(runs[-1].number + 1, 2)
    run_path = os.path.join(settings["work_dir"], f"{settings['run_prefix']}-v{number}")
    out = os.path.join(run_path, "out")
    return load_config(
        SETTINGS_PATH,
        **{key: settings[key] for key in ("work_dir", "base_model_dir", "min_traces")},
        run_dir_override=run_path, out_dir_override=out, checkpoint_dir_override=os.path.join(out, "checkpoints"),
        initial_adapter_dir=source.adapter, initial_adapter_model=source.model,
        best_model=source.model, new_model=f"{settings['name_prefix']}-v{number}",
    )
