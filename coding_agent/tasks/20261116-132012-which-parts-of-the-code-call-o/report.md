# Task 20261116-132012-which-parts-of-the-code-call-o
Goal: Which parts of the code call or import `dialog_names` from `ai/services/investigation/compose_flatten.py`? Say briefly what each caller needs it for. Answer only; do not plan or change anything.
Status: ANSWERED

## Answer (no file changes were made)
Two callers import `dialog_names` from `ai/services/investigation/compose_flatten.py`:

1. `ai/services/investigation/compose_sections.py` (import at line 10, used at line 36) — builds the per-screen unit plan for the app user guide. It calls `dialog_names(shown)` to extract the list of dialog names present in a screen/chunk's evidence dict and stores it as the unit's `dialogs` field, so the guide records which dialogs each screen covers.

2. `core/tests/ai_pack/test_guide_structure.py` (import at line 15) — unit tests for the compose/flatten logic. `test_dialog_names_read_dicts_and_strings` (line 37) directly tests that `dialog_names` handles dict and string entries and skips blank names; `test_every_unit_of_the_live_app_carries_its_dialog_names` (line 44) verifies every live-app guide unit carries its dialog names.

## Work done

## Files changed (exact state)
- none

## Verification
Not applicable: no files were changed.

## Not run / open issues
- Browser E2E, real model quality and anything not listed above as PASSED were not verified by this run.

Tokens (as reported by the provider): in 13745, out 598
