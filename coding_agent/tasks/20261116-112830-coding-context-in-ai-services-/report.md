# Task 20261116-112830-coding-context-in-ai-services-
Goal: `coding_context` in `ai/services/coding/tools.py` has no docstring: write a clear two or three line one from reading its code. Change nothing else.
Status: COMPLETED

## Work done
- P1 Insert docstring on coding_context: done - Added a three-line docstring to coding_context in ai/services/coding/tools.py describing it as a sysadmin-only, read-only tool that returns a budgeted code context for a task via context.pick, with its task and max_chars parameters. Changed nothing else. Did not run tests.

## Files changed (exact state)
- ai/services/coding/tools.py: written

## Verification
Overall: VERIFIED
Checks: 6 passed, 0 failed, 5 skipped, 0 not run
Automated tests: pytest (dev_agent) SKIPPED; django tests PASSED
Browser E2E: NOT PERFORMED (no UI files changed, so it was not required)
- django check: PASSED
- makemigrations --check: PASSED
- pyflakes: PASSED
- pytest (dev_agent): SKIPPED - no changed file belongs to a pytest area
- django tests: PASSED
- eslint: SKIPPED - no matching files changed
- stylelint: SKIPPED - no matching files changed
- htmlhint: SKIPPED - no matching files changed
- prettier: SKIPPED - no matching files changed
- test mapping: PASSED - all 1 changed Python file(s) map to a test area
- line limit (200): PASSED

## Not run / open issues
- Browser E2E, real model quality and anything not listed above as PASSED were not verified by this run.

Tokens (as reported by the provider): in 12229, out 439

## Agent's own summary (unverified claims)
- Added a three-line docstring to coding_context in ai/services/coding/tools.py describing it as a sysadmin-only, read-only tool that returns a budgeted code context for a task via context.pick, with its task and max_chars parameters. Changed nothing else. Did not run tests.
