# Task 20261116-124158-what-does-copy-legacy-settings
Goal: What does `copy_legacy_settings` in `ai/legacy.py` do? Explain it from the code. Answer only; do not plan or change anything.
Status: ANSWERED

## Answer (no file changes were made)
`copy_legacy_settings` (ai/legacy.py) is a one-time migration helper that copies host settings stored in a legacy key/value table into the AI app's `AISetting` model. It reads the `AI_LEGACY_SETTINGS_MODEL` setting ("app_label.Model"); if unset it returns 0. It then guards against running before the target table exists (checks the table via introspection) and skips if the marker row `ai_legacy_settings_copied` already exists. It loads all rows (key, value, description, owner_id) from the legacy model, and for each row whose key starts with one of the configured prefixes (default `ai_`, `speech_`, `image_gen_`), it runs `get_or_create` on `AISetting` — so existing AISetting rows win and are never overwritten. It finally creates the marker row so the copy runs only once, and returns the number of newly created rows. Any failure to load the legacy model/table is swallowed and returns 0 so a later migrate can retry. A `post_migrate_copy` hook wires it to run automatically after the `ai` app is migrated. Old rows are never modified or deleted.

## Work done

## Files changed (exact state)
- none

## Verification
Not applicable: no files were changed.

## Not run / open issues
- Browser E2E, real model quality and anything not listed above as PASSED were not verified by this run.

Tokens (as reported by the provider): in 7913, out 335
