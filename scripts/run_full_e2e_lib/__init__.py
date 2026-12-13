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

from .runner import main  # noqa: E402

__all__ = ["main"]
