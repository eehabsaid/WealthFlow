"""The whole journey: deep walk, records by hand, then every language, theme and screen size.

The deep walk and the CRUD round trips run once, in this process. The read-only sweeps of
every language, theme and screen size run in parallel worker processes (tests/human/worker.py).
"""

import json
import os
import subprocess
import sys

from tests.core.test_context import e2e_base_url
from tests.core.themes import theme_ids
from tests.human.account import create_tester
from tests.human.session import Session
from tests.human.specs import run_all_crud
from tests.human.store import ROOT
from tests.human.sweep import check, sweep_pages

LANGUAGES = ("en", "ar", "fr", "de")
THEMES = tuple(theme_ids())
# name: (width, height, touch phone/tablet)
VIEWPORTS = {
    "small-phone": (360, 740, True),
    "phone": (430, 932, True),
    "phone-landscape": (844, 390, True),
    "tablet": (768, 1024, True),
    "laptop": (1280, 720, False),
    "desktop": (1440, 900, False),
    "wide": (2560, 1440, False),
}


def _csv(name, allowed):
    wanted = os.environ.get(name)
    return [v for v in wanted.split(",") if v in allowed] if wanted else list(allowed)


def _viewports():
    return _csv("WEALTHFLOW_HUMAN_VIEWPORTS", tuple(VIEWPORTS))


def _workers(viewport_count):
    """Browsers that run at once: two or more, up to four, never more than screen sizes."""
    requested = os.environ.get("WEALTHFLOW_HUMAN_WORKERS")
    count = int(requested) if requested else max(2, min(4, os.cpu_count() or 2))
    return max(1, min(count, viewport_count))


def _shards(items, count):
    return [items[i::count] for i in range(count) if items[i::count]]


def _report_worker_results(reporter, shard, out_path, returncode):
    results = None
    if os.path.exists(out_path):
        with open(out_path, encoding="utf-8") as fh:
            results = json.load(fh)
    if results is None or returncode != 0:
        reporter.add_step(f"worker {shard}", "Human journey", "FAIL",
                          f"worker stopped (exit {returncode}) before finishing: nothing is passed for it")
        print(f"  [FAIL] worker {shard} stopped (exit {returncode})", flush=True)
        return
    for step in results["steps"]:
        reporter.add_step(step["label"], "Human journey", step["status"], step["details"],
                          screenshot_path=step["screenshot"])
        if step["status"] == "FAIL":
            print(f"  [FAIL] {step['label']}: {step['details']}", flush=True)


def _run_workers(ctx, reporter, screenshot_logger, credentials, viewports):
    shards = _shards(viewports, _workers(len(viewports)))
    env = dict(os.environ, HUMAN_PASSWORD=credentials[1])
    langs = ",".join(_csv("WEALTHFLOW_HUMAN_LANGS", LANGUAGES))
    themes = ",".join(_csv("WEALTHFLOW_HUMAN_THEMES", THEMES))
    jobs = []
    for index, shard in enumerate(shards):
        out_path = os.path.join(reporter.output_dir, f"human_worker_{index}.json")
        spec = json.dumps([[name, *VIEWPORTS[name]] for name in shard])
        cmd = [sys.executable, "-m", "tests.human.worker", "--base", e2e_base_url(), "--user", credentials[0],
               "--viewports", spec, "--langs", langs, "--themes", themes, "--out", out_path,
               "--shots", screenshot_logger.output_dir, "--worker", str(index)]
        if getattr(ctx, "headed", False):
            cmd.append("--headed")
        jobs.append((shard, out_path, subprocess.Popen(cmd, cwd=ROOT, env=env)))
    print(f"  [HUMAN] {len(shards)} parallel browser(s): {[', '.join(s) for s in shards]}", flush=True)
    for shard, out_path, proc in jobs:
        _report_worker_results(reporter, shard, out_path, proc.wait())


def _deep_walk_and_crud(ctx, reporter, screenshot_logger, credentials):
    first = Session(ctx.browser, e2e_base_url(), credentials, reporter, screenshot_logger, VIEWPORTS["desktop"][:2])
    first.human.language("en")
    first.human.theme("dark")
    check(first, "signed in, first screen")
    sweep_pages(first, "desktop en dark", deep=True)
    run_all_crud(first)
    first.close()


def test_human_journey(ctx, reporter, screenshot_logger):
    """WEALTHFLOW_HUMAN_PART splits the journey for the parallel runner (scripts/e2e_parallel.py):
    "main" = deep walk + CRUD only, "viewports" = the screen-size sweeps only, unset = everything, in order."""
    part = os.environ.get("WEALTHFLOW_HUMAN_PART", "all")
    credentials = create_tester()
    if part in ("all", "main"):
        _deep_walk_and_crud(ctx, reporter, screenshot_logger, credentials)
    if part in ("all", "viewports"):
        _run_workers(ctx, reporter, screenshot_logger, credentials, _viewports())
