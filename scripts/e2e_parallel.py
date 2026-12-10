"""
Parallel job scheduler for scripts/run_full_e2e.py.

Every E2E module (and every screen size of the human journey) is an independent JOB with its own
disposable database copy, its own Django server on its own port and its own browser. Jobs never
share state, so running them side by side changes nothing about what each test does or checks.
Jobs are handed out longest-first to a fixed number of lanes, so the run takes about as long as
the longest job plus a little, instead of the sum of all of them.

Flat sibling of run_full_e2e.py (scripts/ has no sub-packages for entry points).
"""

from __future__ import annotations

import json
import os
import shutil
import socket
import subprocess
import sys
import threading
import time
from concurrent.futures import ThreadPoolExecutor
from dataclasses import dataclass, field

from e2e_modules import FULL_RUN_ORDER, HUMAN_VIEWPORTS
from e2e_process_utils import err, log, wait_for_server

ROOT_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
JOBS_DIR = os.path.join(ROOT_DIR, "test_reports", "_jobs")
HISTORY_PATH = os.path.join(ROOT_DIR, "test_reports", "e2e_job_timings.json")
SEED_WEIGHTS_PATH = os.path.join(ROOT_DIR, "scripts", "e2e_job_weights.json")
UNKNOWN_JOB_SECONDS = 120   # a job nobody has timed yet is scheduled early, as if it were long
READY_TIMEOUT_SECONDS = 60


@dataclass
class Job:
    name: str
    suite_args: list
    env: dict = field(default_factory=dict)
    seconds: float = 0.0
    exit_code: int | None = None
    report_dir: str = ""


def default_lanes() -> int:
    """Each lane is one Chromium + one Django server; the tests mostly wait, so ~1 lane per 2 cores."""
    return max(2, min(10, (os.cpu_count() or 4) // 2))


def build_jobs(module: str) -> list[Job]:
    """One job per module; the human journey is split into its deep/CRUD part and one job per screen size."""
    modules = FULL_RUN_ORDER if module == "all" else [module]
    jobs = []
    for mod in modules:
        if mod == "human":
            jobs.append(Job("human-main", ["--module=human"], {"WEALTHFLOW_HUMAN_PART": "main"}))
            for viewport in HUMAN_VIEWPORTS:
                jobs.append(Job(f"human-{viewport}", ["--module=human"], {
                    "WEALTHFLOW_HUMAN_PART": "viewports",
                    "WEALTHFLOW_HUMAN_VIEWPORTS": viewport,
                    "WEALTHFLOW_HUMAN_WORKERS": "1",
                }))
        else:
            jobs.append(Job(mod, [f"--module={mod}"]))
    return jobs


def _load_json(path: str) -> dict:
    try:
        with open(path, encoding="utf-8") as fh:
            return json.load(fh)
    except (OSError, ValueError):
        return {}


def order_longest_first(jobs: list[Job]) -> list[Job]:
    weights = {**_load_json(SEED_WEIGHTS_PATH), **_load_json(HISTORY_PATH)}
    return sorted(jobs, key=lambda j: -float(weights.get(j.name, UNKNOWN_JOB_SECONDS)))


def save_history(jobs: list[Job]) -> None:
    """Remember how long each job took, so the next run schedules from real numbers (new tests included)."""
    history = _load_json(HISTORY_PATH)
    history.update({j.name: round(j.seconds, 1) for j in jobs if j.exit_code == 0})
    os.makedirs(os.path.dirname(HISTORY_PATH), exist_ok=True)
    with open(HISTORY_PATH, "w", encoding="utf-8") as fh:
        json.dump(history, fh, indent=2, sort_keys=True)


def _free_ports(host: str, count: int, first: int) -> list[int]:
    """Reserve `count` distinct free ports at once (held open until all are chosen, so none repeat)."""
    held, ports = [], []
    try:
        candidate = first
        while len(ports) < count:
            sock = socket.socket()
            try:
                sock.bind((host, candidate))
            except OSError:
                sock.close()
                candidate += 1
                continue
            held.append(sock)
            ports.append(candidate)
            candidate += 1
            if candidate > 65000:
                raise OSError("no free ports for the E2E servers")
    finally:
        for sock in held:
            sock.close()
    return ports


def _remove(path: str) -> None:
    for _ in range(10):
        try:
            if os.path.exists(path):
                os.remove(path)
            return
        except OSError:
            time.sleep(1)   # Windows: the stopped server can hold the file for a moment


def _stop(proc) -> None:
    if proc is not None and proc.poll() is None:
        proc.terminate()
        try:
            proc.wait(timeout=10)
        except subprocess.TimeoutExpired:
            proc.kill()
            proc.wait()


def _run_job(job: Job, base_db: str, base_env: dict, host: str, port: int, stamp: str, print_lock) -> None:
    started = time.time()
    job.report_dir = os.path.join(JOBS_DIR, job.name)
    os.makedirs(job.report_dir, exist_ok=True)
    job_db = os.path.join(ROOT_DIR, f"db_e2e_test_{stamp}_{job.name}.sqlite3")
    env = dict(base_env, **job.env)
    env.update(
        WEALTHFLOW_DB_NAME=os.path.basename(job_db),
        WEALTHFLOW_E2E_PORT=str(port),
        WEALTHFLOW_E2E_REPORT_DIR=job.report_dir,
        WEALTHFLOW_E2E_DOWNLOADS=os.path.join(ROOT_DIR, "test_downloads", job.name),
        WEALTHFLOW_E2E_DISPOSABLE="1",
    )
    server = None
    try:
        shutil.copy2(base_db, job_db)
        server_log = open(os.path.join(job.report_dir, "server.log"), "w")
        server = subprocess.Popen(
            [sys.executable, "manage.py", "runserver", f"{host}:{port}", "--noreload"],
            cwd=ROOT_DIR, env=env, stdout=server_log, stderr=subprocess.STDOUT)
        if not wait_for_server(f"http://{host}:{port}/accounts/login/", READY_TIMEOUT_SECONDS) or server.poll() is not None:
            err(f"[{job.name}] server did not start - see {server_log.name}")
            job.exit_code = 1
            return
        with open(os.path.join(job.report_dir, "output.log"), "w", encoding="utf-8") as out:
            job.exit_code = subprocess.run(
                [sys.executable, os.path.join("scripts", "test_ui_human_full_e2e.py"), *job.suite_args],
                cwd=ROOT_DIR, env=env, stdout=out, stderr=subprocess.STDOUT).returncode
    except Exception as ex:   # a scheduler problem must fail the job, never pass it
        err(f"[{job.name}] could not run: {ex}")
        job.exit_code = 1
    finally:
        _stop(server)
        for suffix in ("", "-wal", "-shm"):
            _remove(job_db + suffix)
        job.seconds = time.time() - started
        with print_lock:
            log(f"job {job.name:<20} {'PASS' if job.exit_code == 0 else 'FAIL'}  {job.seconds:5.0f}s")


def run_jobs(jobs: list[Job], lanes: int, base_db: str, base_env: dict, host: str, first_port: int, stamp: str) -> None:
    shutil.rmtree(JOBS_DIR, ignore_errors=True)
    os.makedirs(JOBS_DIR, exist_ok=True)
    jobs = order_longest_first(jobs)
    lanes = max(1, min(lanes, len(jobs)))
    ports = _free_ports(host, len(jobs), first_port)
    log(f"Running {len(jobs)} job(s) on {lanes} parallel lane(s), longest first")
    print_lock = threading.Lock()
    with ThreadPoolExecutor(max_workers=lanes) as pool:
        futures = [pool.submit(_run_job, job, base_db, base_env, host, port, stamp, print_lock)
                   for job, port in zip(jobs, ports)]
        for future in futures:
            future.result()
