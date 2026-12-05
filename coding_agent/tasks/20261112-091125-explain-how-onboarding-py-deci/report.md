# Task 20261112-091125-explain-how-onboarding-py-deci
Goal: Explain how onboarding.py decides what setup steps a new user still needs.
Status: ANSWERED

## Answer (no file changes were made)
There is no single `onboarding.py` — the logic lives in `core/services/onboarding/wizard_service.py` (class `OnboardingService`), exposed via `core/urls/misc_urls.py` as `api/onboarding/status/` and `api/onboarding/complete/`. How it decides what a new user still needs:

1. **Single gate flag**: `UserProfile.onboarding_completed` (a BooleanField, default `False`, in `core/models/authentication.py`). The `status(user)` method fetches the user's profile through `AuthWorkflowService.get_profile(user)` and returns `"needs_wizard": not profile.onboarding_completed`. So the whole wizard is treated as one unit — the user either still needs it or doesn't. There is no per-step tracking.

2. **Auxiliary state in the same response** (used by the frontend to render the wizard, not to gate steps):
   - `rates_missing`: whether any `ExchangeRate` rows exist at all (global, not per-user).
   - `default_currency`: the user's current base currency via `get_user_base_code(user)`.
   - `multi_currency_enabled`: global setting.
   - `currencies`: the user's own `Currency` rows (`owner=user`, ordered by `order`, `code`).
   - `categories`: the user's own `ExpenseCategory` rows (`owner=user`) with name/icon.

3. **Completion**: `OnboardingService.complete(user, data)` (wrapped in `transaction.atomic`) does the setup in one shot — optionally sets the base currency (`ensure_base_catalog`, `set_user_base_currency`, `prune_egp_for_gulf_user`), creates an employer `Company` via `get_or_create`, creates a cash `BalanceEntry`, and syncs expense categories to exactly the chosen names (deleting unchecked defaults only if no expense uses them). Then it flips `profile.onboarding_completed = True`. A `skip` flag skips all setup and just marks it complete.

4. **Seed on signup**: new users get default expense categories via signals in `core/authentication/views/signals.py` (`seed_default_expense_categories` from `core/services/onboarding/default_categories.py`) and AED is made selectable for the Gulf market. Frontend (`static/js/onboarding/wizard.js`, tested in `core/tests/auth/test_onboarding_wizard.py`) decides after boot from `/api/onboarding/status/` whether to show the first-run wizard.

In short: the decision is binary — `onboarding_completed` on the user's profile — with the status endpoint also surfacing the user's existing currencies/categories and global rate availability so the wizard can pre-fill its steps.

## Work done

## Files changed (exact state)
- none

## Verification
Not applicable: no files were changed.

## Not run / open issues
- Browser E2E, real model quality and anything not listed above as PASSED were not verified by this run.

Tokens (as reported by the provider): in 31810, out 1065
