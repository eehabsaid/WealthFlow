"""Trains the next version on top of the one in Settings, registers it under a new name, and tests it. Settings is never switched."""

from __future__ import annotations

import json
import os
import subprocess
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


def _aside_path(path: str) -> str:
    number, target = 1, path + "-previous"
    while os.path.exists(target):
        number, target = number + 1, f"{path}-previous{number + 1}"
    return target


def _set_model_aside(name: str, log) -> bool:
    """The earlier model of this version is kept in Ollama as <name>-previous, which frees the name. True when the name is free."""
    try:
        listed = subprocess.run(["ollama", "list"], capture_output=True, timeout=120, check=True).stdout.decode("utf-8", "replace")
        if name not in {line.split()[0] for line in listed.splitlines() if line.split()}:
            return True
        for command in (["ollama", "cp", name, f"{name}-previous"], ["ollama", "rm", name]):
            subprocess.run(command, capture_output=True, timeout=1800, check=True)
    except (OSError, subprocess.SubprocessError) as exc:
        log(f"Could not rename the earlier '{name}' in Ollama ({type(exc).__name__}). Start Ollama and run the same command again.")
        return False
    log(f"The earlier '{name}' is kept in Ollama as '{name}-previous'.")
    return True


def _same_file(first: str, second: str) -> bool:
    with open(first, "rb") as one, open(second, "rb") as two:
        return one.read().replace(b"\r\n", b"\n") == two.read().replace(b"\r\n", b"\n")


def train_again(settings: dict, version: int, *, dry_run: bool = False, fresh: bool = False, log: Callable[[str], None] = print) -> dict:
    """Trains version N again with today's approved examples, from the model in Settings. The earlier run folder and model are kept as "-previous".
    The same command continues after a crash."""
    runs = runs_mod.finished_runs(settings)
    name, current = f"{settings['name_prefix']}-v{version}", pipeline.current_model()
    if version < 3 or any(run.number > version for run in runs):
        raise ValueError("Only the newest version (3 or higher) can be trained again.")
    if current == name:
        raise ValueError(f"Settings uses '{name}', the model you want to replace. Select the one it was trained from and run again.")
    source = runs_mod.source_run([run for run in runs if run.number < version], current)
    cfg = runs_mod.new_config(settings, runs, source, version)
    folder = runs_mod.version_dir(settings)
    dataset, new, older, removed = write_dataset(source, folder)
    log(f"{name} again, continuing from {source.model}. {new} new examples + {older} earlier ones, {removed} removed.")
    if new < cfg.min_traces:
        log(f"Not enough new examples: {new} of {cfg.min_traces}. Nothing was changed.")
        return {"status": "too_few", "model": name}
    done = next((run for run in runs if run.number == version), None)
    if done and _same_file(done.train_file, dataset) and not fresh:
        if os.path.isfile(os.path.join(done.path, runs_mod.REGISTERED)):
            log(f"{name} is already trained on exactly these examples and is in Ollama.")
            return {"status": "registered", "model": name}
    elif done:
        if dry_run:
            log(f"Dry run: {os.path.basename(done.path)} would be kept as '-previous' and {name} trained again.")
            return {"status": "dry_run", "model": name}
        os.rename(done.path, _aside_path(done.path))
    outcome = train_stage.run_prepared(cfg, dataset, new, source.model, dry_run=dry_run, fresh=fresh, log=log)
    if reason := train_stage.explain(outcome):
        log(reason)
    status = outcome["status"]
    if status in ("trained", "reused"):
        replaced = os.path.exists(train_stage.run_dir(cfg) + "-previous")
        status = _register(cfg, source.model, log) if not replaced or _set_model_aside(name, log) else "register_failed"
    return {"status": status, "model": name}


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
