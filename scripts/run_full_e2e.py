#!/usr/bin/env python3
"""
run_full_e2e.py — the ONE command to run WealthFlow's full human-QA E2E
suite safely, end to end, on any OS (Windows/macOS/Linux — no bash needed).

SPEED (parallel lanes)
----------------------
The run is split into independent JOBS: one per module, and the human journey is split into its
deep-walk/CRUD part plus one job per screen size. Every job gets its OWN copy of the disposable
database, its OWN Django server (own port) and its OWN browser, so jobs cannot affect each other
and no test, check or expectation is skipped or changed. Jobs are handed out longest-first to
--lanes parallel lanes (default: about one lane per 2 CPU cores, max 10; 1 when --headed).
The time of every job is remembered in test_reports/e2e_job_timings.json so the next run schedules
from real numbers, and a brand-new module or test is picked up automatically (scheduled early until timed).

    python scripts/run_full_e2e.py --headless                # fastest: auto lanes
    python scripts/run_full_e2e.py --headless --lanes=12     # choose the number of lanes yourself
    python scripts/run_full_e2e.py --headless --lanes=1      # one job at a time (still a fresh DB per job)
    python scripts/run_full_e2e.py --headless --serial       # classic: one server, one shared DB, modules in order
    python scripts/run_full_e2e.py --headless --parallel     # same as no flag (parallel is the default)

WHAT THIS FIXES vs. the previous setup
---------------------------------------
1. scripts/test_ui_human_full_e2e.py (the suite that actually covers every
   module/page/tab/CRUD flow) was running directly against the real
   db.sqlite3, relying only on backup+restore around it. This script now
   makes that suite run against a disposable COPY instead — production is
   never opened by the app process at all, matching the same safe pattern
   already used by scripts/run_e2e_tests.sh's pytest path.
2. tests/modules/* (16 module test files/packages) were never actually wired
   into anything pytest could discover. They ARE correctly wired into
   scripts/test_ui_human_full_e2e.py already (that script imports and
   calls each one directly, not via pytest) — this wrapper is what makes
   that comprehensive suite the thing that actually gets run, safely.
3. One command instead of several manual steps (copy db, migrate, start
   server, wait, run suite, stop server, verify/restore, clean up).

USAGE
-----
    python scripts/run_full_e2e.py
    python scripts/run_full_e2e.py --mode=smoke
    python scripts/run_full_e2e.py --mode=module --module=fixed_assets
    python scripts/run_full_e2e.py --mode=module --module=budgets
    python scripts/run_full_e2e.py --mode=module --module=import_data
    python scripts/run_full_e2e.py --mode=module --module=pwa
    python scripts/run_full_e2e.py --mode=module --module=gulf_market
    python scripts/run_full_e2e.py --mode=module --module=legal      # public Privacy/Terms pages (incl. scroll check)
    python scripts/run_full_e2e.py --mode=module --module=owner_setup   # AI default-key warning + Paymob regional test button
    python scripts/run_full_e2e.py --mode=module --module=recurring_auto_post   # Budgets auto-post switch
    python scripts/run_full_e2e.py --mode=module --module=account_deletion   # grace-period delete / restore flow
    python scripts/run_full_e2e.py --mode=module --module=design_system   # tokens, 2-decimal money, chart contrast, mobile overflow
    python scripts/run_full_e2e.py --mode=module --module=settings   # also covers the Legal Text editor tab
    python scripts/run_full_e2e.py --headed --slowmo=250

Any arguments not listed below are passed straight through to
scripts/test_ui_human_full_e2e.py (--mode, --module, --page, --lang,
--theme, --device, --headed, --headless, --slowmo, --screenshots).

SAFETY GUARANTEE
-----------------
- db.sqlite3 is backed up before anything else runs.
- The Django server this script starts is pointed at a disposable COPY via
  the WEALTHFLOW_DB_NAME env var — the real db.sqlite3 is never opened by
  the app during the run.
- On ANY outcome (pass, fail, or crash of this wrapper itself), db.sqlite3
  is diffed against its pre-run backup and restored automatically if it
  changed — this is a redundant safety net on top of #2, not the primary
  mechanism, since #2 already means it shouldn't change at all.
- The disposable copy and its WAL/SHM sidecars are deleted on exit.
- Exit code mirrors the underlying suite's exit code (0 = clean pass).
"""

from __future__ import annotations

import argparse
import os
import shutil
import subprocess
import sys
import time
from datetime import datetime

from e2e_process_utils import (
    log,
    err,
    choose_port,
    files_identical,
    install_signal_handlers,
)

ROOT_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT_DIR)

from e2e_merge import merge_reports, print_summary  # noqa: E402
from e2e_parallel import Job, build_jobs, default_lanes, run_jobs, save_history  # noqa: E402

PROD_DB = os.path.join(ROOT_DIR, "db.sqlite3")
SERVER_HOST = os.environ.get("WEALTHFLOW_E2E_HOST", "127.0.0.1")
SERVER_PORT = os.environ.get("WEALTHFLOW_E2E_PORT", "8000")

_REFRESH_INDEX = (
    "from ai.services.knowledge_index import indexer; indexer.refresh()"
)


def _prepare_base_database(base_db: str, has_prod_db: bool, env: dict) -> int:
    """Copy production once, migrate and seed that ONE copy; every job then starts from a copy of it."""
    if has_prod_db:
        shutil.copy2(PROD_DB, base_db)
    log("Applying pending migrations to the TEST database only")
    if subprocess.run([sys.executable, "manage.py", "migrate", "--noinput"], cwd=ROOT_DIR, env=env).returncode != 0:
        err("Migration against the disposable copy failed - aborting before starting any server.")
        return 1
    if subprocess.run([sys.executable, os.path.join("scripts", "e2e_seed.py")], cwd=ROOT_DIR, env=env).returncode != 0:
        err("E2E seeding failed - aborting before starting any server.")
        return 1
    # Refresh the shared source-code index once, so the servers don't all try to at boot.
    subprocess.run([sys.executable, "manage.py", "shell", "-c", _REFRESH_INDEX], cwd=ROOT_DIR, env=env,
                   stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    return 0


def main() -> int:
    install_signal_handlers()
    parser = argparse.ArgumentParser(add_help=False)
    parser.add_argument("--lanes", type=int, default=None)
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--serial", action="store_true")
    mode.add_argument("--parallel", action="store_true")
    parser.add_argument("--module", default="all")
    own, suite_args = parser.parse_known_args()
    suite_args = list(suite_args)

    if "--headed" not in suite_args and "--headless" not in suite_args:
        suite_args.append("--headed")
        log("No --headed/--headless flag given - defaulting to --headed so the browser is visible.")
    headed = "--headed" in suite_args and "--headless" not in suite_args
    lanes = 1 if own.serial else own.lanes or int(os.environ.get("WEALTHFLOW_E2E_LANES", 0)) or (1 if headed else default_lanes())

    try:
        first_port = choose_port(SERVER_HOST, SERVER_PORT, "WEALTHFLOW_E2E_PORT" in os.environ)
    except OSError as ex:
        err(f"Requested E2E port {SERVER_PORT} is unavailable: {ex}")
        return 2

    has_prod_db = os.path.exists(PROD_DB)
    if not has_prod_db:
        log("No local db.sqlite3 (it is untracked) - the disposable DB starts empty and is seeded by scripts/e2e_seed.py")

    stamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    backup_db = os.path.join(ROOT_DIR, f"db.sqlite3.bak.{stamp}")
    base_db = os.path.join(ROOT_DIR, f"db_e2e_test_{stamp}.sqlite3")
    if has_prod_db:
        log(f"Backing up production database -> {os.path.basename(backup_db)}")
        shutil.copy2(PROD_DB, backup_db)

    env = os.environ.copy()
    env["WEALTHFLOW_DB_NAME"] = os.path.basename(base_db)
    env["DJANGO_SETTINGS_MODULE"] = "wealthflow.settings"
    env["WEALTHFLOW_E2E_HOST"] = SERVER_HOST
    env["PYTHONPATH"] = os.pathsep.join(filter(None, [ROOT_DIR, env.get("PYTHONPATH")]))

    started_at = time.time()
    suite_exit_code = 1
    try:
        code = _prepare_base_database(base_db, has_prod_db, env)
        if code:
            return code
        jobs = [Job("serial", [f"--module={own.module}"])] if own.serial else build_jobs(own.module)
        for job in jobs:
            job.suite_args = job.suite_args + suite_args
        log(f"Running the full human-QA E2E suite against disposable TEST databases ({lanes} lane(s))...")
        run_jobs(jobs, lanes, base_db, env, SERVER_HOST, first_port, stamp)
        reporter = merge_reports(jobs, "test_reports", started_at)
        print_summary(reporter, jobs, time.time() - started_at)
        if not own.serial:
            save_history(jobs)
        clean = reporter.failed_count == 0 and all(j.exit_code == 0 for j in jobs)
        suite_exit_code = 0 if clean else 1
    finally:
        for suffix in ("", "-wal", "-shm"):
            path = base_db + suffix
            if os.path.exists(path):
                os.remove(path)
        log(f"Removed disposable test database ({os.path.basename(base_db)})")
        if os.path.exists(PROD_DB) and os.path.exists(backup_db):
            if not files_identical(PROD_DB, backup_db):
                err("Production database changed during the test run - restoring from backup automatically.")
                shutil.copy2(backup_db, PROD_DB)
            else:
                log("Verified production database is untouched.")

        if has_prod_db:
            log(f"Production db backup kept at: {os.path.basename(backup_db)}")

    log(f"Suite finished with exit code {suite_exit_code}.")
    return suite_exit_code


if __name__ == "__main__":
    sys.exit(main())
