# Task 20261112-104519-explain-how-appsettings-seeded
Goal: Explain how AppSettings seeded by seed_data.py differs from AISetting used by the AI app.
Status: ANSWERED

## Answer (no file changes were made)
They are two separate key/value tables with the same get/set API but different owners and different data. AppSettings (core/models/settings.py) is the platform-wide core settings table (unique on key+owner); seed_data.py's SETTINGS_DATA populates it with four global rows (owner=NULL): active_language=en, active_currency=EGP, available_languages (JSON list of en/ar), and app_title=WealthFlow. These are app-level UI/locale defaults, not AI settings. AISetting (ai/models/ai_setting.py) is the AI app's own table for ai_*/speech_*/image_gen_* keys; it is never touched by seed_data.py. Both models share the same shape (key, value, description, nullable owner FK, unique_together [key, owner]) and an identical get()/set() pattern where owner=NULL is the global default and a per-user row overrides it — including the same _on_general_ai() rule that, for keys in AI_USER_SETTING_KEYS, ignores the user's own rows unless their USE_GENERAL flag is false. In short: seed_data.py seeds core AppSettings with general locale/title defaults, while the AI app reads/writes its AI-specific settings in the parallel AISetting table.

## Work done

## Files changed (exact state)
- none

## Verification
Not applicable: no files were changed.

## Not run / open issues
- Browser E2E, real model quality and anything not listed above as PASSED were not verified by this run.

Tokens (as reported by the provider): in 24507, out 462
