# Task 20261116-122857-add-a-short-docstring-to-find-
Goal: Add a short docstring to `find_examples` in `ai/services/app_knowledge/examples.py` saying what it does, what it takes and what it returns. Change nothing else.
Status: COMPLETED

## Work done
- P1 Add docstring to find_examples: done - Added a short docstring to find_examples in ai/services/app_knowledge/examples.py describing its purpose, parameters, and return value; no other changes. Did not run tests or verify behavior.

## Files changed (exact state)
- ai/services/app_knowledge/examples.py: written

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

Tokens (as reported by the provider): in 12356, out 791

## Agent's own summary (unverified claims)
- Added a short docstring to find_examples in ai/services/app_knowledge/examples.py describing its purpose, parameters, and return value; no other changes. Did not run tests or verify behavior.
