# Task 20261112-143725-add-return-type-hints-to-the-f
Goal: Add return type hints to the functions in core/services/billing/decorators.py.
Status: COMPLETED

## Work done
- P1 Edit decorators.py with typing hints: done - Added return type hints to core/services/billing/decorators.py: imported Callable/TypeVar/HttpRequest, added a TypeVar T, and annotated subscription_required and its _wrapped, plus the decorator/_wrapped of feature_required and plan_required (decorator: Callable[..., T] -> Callable[..., T], wrapper -> T, request: HttpRequest). Verified the file parses via ast; no test module covers this file, so I

## Files changed (exact state)
- core/services/billing/decorators.py: written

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

Tokens (as reported by the provider): in 18002, out 1299

## Agent's own summary (unverified claims)
- Added return type hints to core/services/billing/decorators.py: imported Callable/TypeVar/HttpRequest, added a TypeVar T, and annotated subscription_required and its _wrapped, plus the decorator/_wrapped of feature_required and plan_required (decorator: Callable[..., T] -> Callable[..., T], wrapper -> T, request: HttpRequest). Verified the file parses via ast; no test module covers this file, so I did not run tests.
