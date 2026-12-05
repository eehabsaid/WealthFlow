"""Trains the next version on top of the one in Settings, registers it under a new name, and tests it. Settings is never switched."""

from __future__ import annotations

import json
import os
from typing import Callable

from ai.training.services import evaluate, ollama_stage, pipeline, train_stage
from ai.training.services.config import load as load_config
from ai.training.services.versions import runs as runs_mod
from ai.training.services.versions.cleaning import figure_from_nowhere
from ai.training.services.versions.store import APPROVED, line_key, load_store


def write_dataset(source, folder: str) -> tuple[str, int, int, int]:
    """(file, new examples, older examples replayed so it does not forget them, removed as figures from nowhere).
    The removed ones are listed in removed_figures.jsonl; the earlier training files are never changed."""
    older, new, removed, seen = [], [], [], set()
    with open(source.train_file, encoding="utf-8") as fh:
        for line in fh:
            if line.strip():
                example = json.loads(line)
                seen.add(line_key(example))
                (removed if figure_from_nowhere(example) else older).append(line.rstrip("\n"))
    for key, row in load_store(folder).items():
        if row["decision"] == APPROVED and key not in seen:
            (removed if figure_from_nowhere(row["example"]) else new).append(json.dumps(row["example"], ensure_ascii=False))
    os.makedirs(folder, exist_ok=True)
    target = os.path.join(folder, "next_train.jsonl")
    for path, lines in ((target, [*older, *new]), (os.path.join(folder, "removed_figures.jsonl"), removed)):
        with open(path, "w", encoding="utf-8") as fh:
            fh.write("".join(line + "\n" for line in lines))
    return target, len(new), len(older), len(removed)


def _register(cfg, source_model: str, log) -> str:
    made = train_stage.finished_export(cfg)
    if not (made["gguf"] and made["mmproj"] and made["vision_assets"]):
        log("The model export is incomplete: nothing was registered.")
        return "export_incomplete"
    files = made["gguf_files"] or [made["gguf"]]
    log("Registering in Ollama. Nothing is shown for a long time (up to 30 minutes): do not stop it.")
    if not ollama_stage.register(source_model, files, made["mmproj"], cfg.new_model, train_stage.run_dir(cfg), log):
        return "register_failed"
    with open(os.path.join(train_stage.run_dir(cfg), runs_mod.REGISTERED), "w", encoding="utf-8") as fh:
        fh.write(cfg.new_model + "\n")
    log(f"New model '{cfg.new_model}' is in Ollama. Your model in Settings is unchanged ('{source_model}').")
    return "registered"


def train_next(settings: dict, *, dry_run: bool = False, fresh: bool = False, log: Callable[[str], None] = print) -> dict:
    runs = runs_mod.finished_runs(settings)
    source = runs_mod.source_run(runs, pipeline.current_model())
    left = runs_mod.unregistered(runs, source)
    if left and not fresh:
        cfg = runs_mod.new_config(settings, runs, source, left.number)
        log(f"{left.model} is already trained but not in Ollama: registering it.")
        return {"status": "dry_run" if dry_run else _register(cfg, source.model, log), "model": left.model}
    cfg = runs_mod.new_config(settings, runs, source)
    dataset, new, older, removed = write_dataset(source, runs_mod.version_dir(settings))
    log(f"Next version: {cfg.new_model}, continuing from {source.model} ({os.path.basename(source.path)}). "
        f"{new} new examples + {older} earlier ones. "
        f"{removed} removed: they state a figure without looking it up (removed_figures.jsonl).")
    if new < cfg.min_traces:
        log(f"Not enough new examples: {new} of {cfg.min_traces}. Nothing was trained.")
        return {"status": "too_few", "model": cfg.new_model}
    outcome = train_stage.run_prepared(cfg, dataset, new, source.model, dry_run=dry_run, fresh=fresh, log=log)
    if reason := train_stage.explain(outcome):
        log(reason)
    status = outcome["status"]
    if status in ("trained", "reused"):
        status = _register(cfg, source.model, log)
    return {"status": status, "model": cfg.new_model}


def evaluate_newest(settings: dict, user, *, log: Callable[[str], None] = print) -> dict:
    """The model in Settings against the newest version, on the same frozen test questions."""
    runs = runs_mod.finished_runs(settings)
    current = pipeline.current_model()
    if not runs or runs[-1].model == current:
        raise ValueError("There is no newer version to test.")
    cfg = load_config(runs_mod.SETTINGS_PATH, ollama_models_dir=settings["ollama_models_dir"])
    folder = runs_mod.version_dir(settings)   # its own, larger frozen test set; test questions are never training questions
    result = evaluate.run(user, cfg, current, out_dir=os.path.join(folder, "reports"), log=log,
                          model_roles=[("Current", current), ("New", runs[-1].model)], benchmark_dir=os.path.join(folder, "benchmark"))
    log(result.get("report") or f"Test check: {result}")
    return result
