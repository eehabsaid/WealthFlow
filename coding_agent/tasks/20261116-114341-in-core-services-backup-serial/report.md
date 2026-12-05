# Task 20261116-114341-in-core-services-backup-serial
Goal: In `core/services/backup_serializer/instance_serialization.py`, add type annotations to `serialize_instance` (every parameter and the return type). Keep the behavior exactly the same and change nothing else.
Status: COMPLETED

## Work done
- P1 Annotate serialize_instance signature: done - Added type annotations to serialize_instance in core/services/backup_serializer/instance_serialization.py: instance parameter annotated as Any (it accepts any model instance), field_map already annotated dict, return type already dict[str, Any]. No other changes. Did not run tests.

## Files changed (exact state)
- core/services/backup_serializer/instance_serialization.py: written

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

Tokens (as reported by the provider): in 12202, out 521

## Agent's own summary (unverified claims)
- Added type annotations to serialize_instance in core/services/backup_serializer/instance_serialization.py: instance parameter annotated as Any (it accepts any model instance), field_map already annotated dict, return type already dict[str, Any]. No other changes. Did not run tests.
