# Report — Fix `manage.py test --parallel` on Windows (2026-12-01)

## Goal
Enable `manage.py test --parallel 4` on Windows without breaking `StaticLiveServerTestCase` or impacting actual app runtime.

## What was done
1. **Shared test DB PID** ([wealthflow/settings.py](file:///d:/MyApps/WealthFlow/wealthflow/settings.py)): Added `_TEST_DB_PID = os.environ.setdefault("WEALTHFLOW_TEST_DB_PID", str(os.getpid()))` so spawned `--parallel` workers resolve the same base test DB path as the parent process.
2. **Custom parallel test runner** ([wealthflow/test_runner.py](file:///d:/MyApps/WealthFlow/wealthflow/test_runner.py)): Added `WealthFlowTestRunner` + `WealthFlowParallelTestSuite` (`process_setup`) so spawned workers use their own cloned `.sqlite3` file instead of Django's hardcoded `file:<alias>_<id>.sqlite3?mode=ro` -> `memorydb_` path. `TEST_RUNNER` is only imported by `manage.py test`, so app runtime (`runserver`/WSGI/ASGI) is untouched.
3. **Unit tests** ([core/tests/system/test_parallel_runner.py](file:///d:/MyApps/WealthFlow/core/tests/system/test_parallel_runner.py)): Added 3 tests covering runner wiring, cloned file DB routing, and `:memory:` fallback.

## Validation
- `.\venv\Scripts\python.exe manage.py check`: **PASSED** (0 issues)
- `.\venv\Scripts\python.exe -m pyflakes` on touched files: **PASSED**
- `npm run validate`: **PASSED** (ESLint, Stylelint, HTMLHint, Prettier)
- `.\venv\Scripts\python.exe manage.py test core.tests.system.test_parallel_runner`: **PASSED** (3/3 in 0.002s)
- `.\venv\Scripts\python.exe manage.py test core.tests.system --parallel 4`: **PASSED** (43/43 in 5.087s)
- `.\venv\Scripts\python.exe manage.py test --parallel 4`: **FAILED** in this sandboxed environment at `ai.tests.test_ai_image_server` (`AssertionError: 'is running' not found...`) and `TypeError: cannot pickle 'traceback' object` (`tblib` not installed in `venv`).
- `.\venv\Scripts\python.exe manage.py test core --parallel 4`: **FAILED** in this sandboxed environment at `snapshot.py` (`git clone --quiet --shared` exit 128) and `TypeError: cannot pickle 'traceback' object`.
- Not run: `black`, `isort`, `pyright`, `djLint`, `npm audit`, `scripts/run_full_e2e.py`, and Settings > Documentation (no UI/docs changes).
