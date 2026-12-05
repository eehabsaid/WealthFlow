# Task 20261112-091215-explain-how-settings-py-stores
Goal: Explain how settings.py stores per-user AI configuration and how it's read elsewhere.
Status: ANSWERED

## Answer (no file changes were made)
Per-user AI configuration is stored in the AI app's own model, not in wealthflow/settings.py.

Storage — `ai/models/ai_setting.py` (AISetting):
- A key/value table: `key` (CharField), `value` (TextField), `description`, and `owner` FK to AUTH_USER_MODEL (nullable). `Meta.unique_together = ["key", "owner"]`.
- A row with `owner=None` is the global/default value; a row with `owner=<user>` is that user's override.
- Classmethod `set(key, value, user=None)` does `update_or_create(key, owner=user_or_None)` — an unauthenticated/None user always writes the global row.
- Classmethod `get(key, default=None, user=None)` reads: if a user is given AND the key is in `AI_USER_SETTING_KEYS` AND the user is not on the "general settings" mode, it returns the user's own row if present; it then falls back to the global (`owner=None`) row, else `default`.
- `_on_general_ai(key, user)` checks the per-user flag row `ai_use_general_settings` (constant `USE_GENERAL_KEY`): default is "true" (user runs on the general/global settings), and only an explicit false/0/no opts the user in to their own rows. This flag itself is a per-user row.

Key classification — `ai/constants.py`:
- `AI_USER_SETTING_KEYS` (frozenset) lists the only keys a user may own: ai_enabled, ai_provider, ai_model, ai_temperature, ai_context_size, ai_timeout, ai_system_prompt, ai_max_tokens, ai_top_p, ai_top_k, ai_repeat_penalty, ai_seed, ai_keep_alive, ai_history_window, ai_context_token_budget, and the per-provider model/api_key pairs for openai/claude/gemini. Everything else (permission tier, read-only, Ollama URL, Azure endpoint, pipeline switches) is sysadmin-only and always resolves to the global row.
- Also defines usage-limit keys (ai_monthly_token_limit per user, ai_default_monthly_token_limit global).

Reading elsewhere:
- Provider layer: `ai/integrations/ai_provider/factory.py` reads `ai_enabled`/`ai_provider` via `AISetting.get(..., user=user)`; each provider config (ollama_provider.py, ollama_options.py, openai_provider/config.py, claude_provider/config_mixin.py, gemini_provider/config_mixin.py, azure_openai_provider/config.py) reads its keys the same way, with explicit `default` fallbacks.
- Views: `ai/views/settings/ai_user_settings_views.py` (`AIUserSettingsView`, GET/POST /api/settings/ai/me/) is the per-user UI endpoint — GET builds the payload, POST validates (never accepts ai_permission_tier/ai_read_only from a user, forces provider to USER_PROVIDERS), persists via `persist_user_ai_settings`, and toggles the `ai_use_general_settings` flag via `set_use_general`.
- Sysadmin global settings go through `ai/views/settings/ai_settings_views.py` (AISettingsView), wired into core via `core/views/settings/exports_market_gold_ai.py`.
- Backup export includes AISetting rows (`core/services/backup_serializer/export_order.py`), and tests in `core/tests/ai_pack/` exercise the global-vs-per-user fallback (e.g. test_ai_export_misc.py sets a key globally and per-user and asserts the resolution).

So: one table, nullable owner; user rows are optional overrides gated by a per-user "use general" flag and a whitelist of user-ownable keys; every reader goes through `AISetting.get(key, default, user=...)` which transparently falls back to the global row.

## Work done

## Files changed (exact state)
- none

## Verification
Not applicable: no files were changed.

## Not run / open issues
- Browser E2E, real model quality and anything not listed above as PASSED were not verified by this run.

Tokens (as reported by the provider): in 50992, out 1291
