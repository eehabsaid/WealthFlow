# Task 20261112-104350-explain-how-onboardingservice-
Goal: Explain how OnboardingService decides the wizard is complete versus just started.
Status: ANSWERED

## Answer (no file changes were made)
OnboardingService (core/services/onboarding/wizard_service.py) decides the wizard's state with a single persisted flag on the user's profile, not by inspecting what data exists.

Just started / needs the wizard: OnboardingService.status(user) calls AuthWorkflowService.get_profile(user) and reports "needs_wizard": not profile.onboarding_completed. A new user's profile has onboarding_completed = False, so needs_wizard is True and the wizard is shown. status() also assembles the payload the wizard needs (default currency, currency list, categories, rates_missing), but the started-vs-complete decision itself is entirely the onboarding_completed boolean.

Complete: OnboardingService.complete(user, data) is the one-shot completion. Inside an atomic transaction it either applies the submitted setup (base currency via ensure_base_catalog/set_user_base_currency, employer Company, cash BalanceEntry, and _sync_categories for expense categories) or skips all of that when data.get("skip") is set. In both branches it then sets profile.onboarding_completed = True and saves that single field. After that, status() returns needs_wizard: False, so the wizard is considered done.

Key points: completion is a profile flag, not derived from whether a currency/category/account actually exists; skipping still marks it complete; and the flag is only ever set to True in this service (never reset here).

## Work done

## Files changed (exact state)
- none

## Verification
Not applicable: no files were changed.

## Not run / open issues
- Browser E2E, real model quality and anything not listed above as PASSED were not verified by this run.

Tokens (as reported by the provider): in 3743, out 353
