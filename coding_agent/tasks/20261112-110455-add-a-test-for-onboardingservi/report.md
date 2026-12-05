# Task 20261112-110455-add-a-test-for-onboardingservi
Goal: Add a test for OnboardingService.status() when the user has no profile yet.
Status: COMPLETED

## Work done
- P1 Add test_no_profile_yet to OnboardingWizardTests: done - Added test_no_profile_yet to OnboardingWizardTests in core/tests/auth/test_onboarding_wizard.py: it deletes the user's UserProfile (the post_save signal on User auto-creates one, confirmed in core/authentication/views/signals.py), asserts status() reports needs_wizard, and that get_profile recreates the profile row. All 8 tests in the module pass. Did not check other test modules or the broader su

## Files changed (exact state)
- core/tests/auth/test_onboarding_wizard.py: written

## Verification
Overall: NOT VERIFIED (some checks did not run)
Checks: 4 passed, 0 failed, 5 skipped, 1 not run
Automated tests: pytest (dev_agent) SKIPPED; django tests NOT RUN
Browser E2E: NOT PERFORMED (no UI files changed, so it was not required)
- django check: PASSED
- makemigrations --check: PASSED
- pyflakes: PASSED
- pytest (dev_agent): SKIPPED - no changed file belongs to a pytest area
- django tests: NOT RUN - no test module is mapped to the changed files (test_areas in config.json)
- eslint: SKIPPED - no matching files changed
- stylelint: SKIPPED - no matching files changed
- htmlhint: SKIPPED - no matching files changed
- prettier: SKIPPED - no matching files changed
- line limit (200): PASSED

## Not run / open issues
- NOT RUN: django tests - no test module is mapped to the changed files (test_areas in config.json)
- Browser E2E, real model quality and anything not listed above as PASSED were not verified by this run.

Tokens (as reported by the provider): in 165938, out 2585

## Agent's own summary (unverified claims)
- Added test_no_profile_yet to OnboardingWizardTests in core/tests/auth/test_onboarding_wizard.py: it deletes the user's UserProfile (the post_save signal on User auto-creates one, confirmed in core/authentication/views/signals.py), asserts status() reports needs_wizard, and that get_profile recreates the profile row. All 8 tests in the module pass. Did not check other test modules or the broader suite.
