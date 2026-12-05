# Report — Removing Amazon Bedrock / Ergo (2026-12-03)

## Result

Removed the Bedrock/Ergo implementation, settings, translations, documentation-source entries, and Bedrock-only tests. The five commits after the original Bedrock integration remain in place; only Bedrock-specific portions of mixed files were removed. The VS Code Coding Agent extension was rebuilt at its pre-Bedrock version, `0.1.0`.

No commit, push, branch, reset, or database modification was performed.

## Tracked files changed

### Modified

- `ai/constants.py`
- `ai/dev_agent/README.md`
- `ai/dev_agent/providers/registry.py`
- `ai/dev_agent/settings/store.py`
- `ai/dev_agent/tests/test_web_e2e_shared.py`
- `ai/dev_agent/vscode_extension/package.json`
- `ai/dev_agent/vscode_extension/src/bridge.ts`
- `ai/dev_agent/vscode_extension/src/commands.ts`
- `ai/dev_agent/vscode_extension/src/host.ts`
- `ai/dev_agent/vscode_extension/src/test/extension.test.ts`
- `ai/dev_agent/vscode_extension/src/test/webview.test.ts`
- `ai/dev_agent/web/js/app.js`
- `ai/dev_agent/web/js/settings.js`
- `ai/doc_engine/content/page_descriptions.json`
- `ai/integrations/ai_provider/__init__.py`
- `ai/integrations/ai_provider/factory.py`
- `ai/tests/test_ai_multi_provider_providers.py`
- `ai/tests/test_ai_multi_provider_security.py`
- `ai/views/settings/ai_connection_test_views.py`
- `ai/views/settings/ai_settings_get_helpers.py`
- `ai/views/settings/ai_settings_save_helpers.py`
- `ai/views/settings/ai_settings_views.py`
- `ai/views/settings/ai_user_settings_helpers.py`
- `ai/views/settings/ai_user_settings_views.py`
- `static/i18n/ar.json`
- `static/i18n/de.json`
- `static/i18n/en.json`
- `static/i18n/fr.json`
- `static/js/settings/ai_advisor/connection_test.js`
- `static/js/settings/ai_advisor/my_settings.js`
- `static/js/settings/ai_advisor/provider_fields.js`
- `static/js/settings/ai_advisor/save_settings.js`
- `tests/modules/settings/__init__.py`
- `coding_agent/memory/lessons.md` (records the E2E documentation-generation side effect)
- `coding_agent/memory/tasks.jsonl` (records this completed task)

### Deleted Bedrock-only files

- `ai/dev_agent/providers/bedrock.py`
- `ai/dev_agent/tests/test_bedrock.py`
- `ai/integrations/bedrock_provider/__init__.py`
- `ai/integrations/bedrock_provider/codec.py`
- `ai/integrations/bedrock_provider/config.py`
- `ai/integrations/bedrock_provider/provider.py`
- `ai/integrations/bedrock_provider/validation.py`
- `ai/tests/test_bedrock_provider/__init__.py`
- `ai/tests/test_bedrock_provider/test_provider.py`
- `ai/tests/test_bedrock_provider/test_settings.py`
- `ai/views/settings/bedrock_settings.py`
- `tests/modules/settings/ai_bedrock.py`

## Validation

- VS Code extension tests: **13 passed, 3 skipped, 0 failed**.
- Coding Agent tests: **704 passed, 5 skipped**.
- Focused WealthFlow provider/security tests: **14 passed**.
- Django suite: **2,624 tests; command succeeded**.
- `manage.py check`: passed.
- Full headless E2E: **327 passed, 0 failed**.
- `npm run validate` and `npm run format`: passed.
- Changed-file Pyright and pyflakes: passed.
- Locale JSON parsed; all four locale key sets match at **3,112 keys**.
- `git diff --check`: passed.
- Final tracked diff: **47 files** (35 modified, 12 deleted), including the required task-memory updates.
- Bedrock/Ergo search in active `ai/`, `static/`, and `tests/`: no references found.
- Rebuilt VSIX: version `0.1.0`, 53 entries, 64,585 bytes, SHA-256 `EE23CAB1C29ED9EF9DD8C3E679D1F0346E5446693D14EF5127E4E38DE291D5B9`. Packaging warned that no LICENSE file was present.
- Main database SHA-256 remained `162AD2585B00E10229ABDEDC2F6CC9472927C486B405505138BA3D876EB2F8FA`.

## Existing validation issues and local test artifacts

- Repo-wide pyflakes reports pre-existing unused imports under `unsloth_compiled_cache`.
- Isort reports 11 changed Python files; comparison against `HEAD` confirms the same 11 already fail there. Two other pre-existing import-order failures were improved by the removal.
- djLint reports formatting differences in 19 untouched templates.
- `npm audit` reported 9 dependency advisories; no dependency changes were made.
- Black was unavailable and was not installed.
- The E2E documentation scenario regenerated ignored `docs/` output. The ten changed `latest` guide files were restored from the immediately preceding snapshot; the E2E-created snapshot and log were removed. The tree count and byte total returned to their task-start values (606 files; 1,445,579,685 bytes), and `latest` now matches the previous snapshot. The generator also rewrote `docs/generated/runtime/status.json`; no pre-run copy of that specific runtime file was available for byte-for-byte comparison.
- E2E created `db.sqlite3.bak.20261203_113906` and `e2e_server_20261203_113906.log`. They were left in place rather than deleting local files without explicit approval. The production database itself remained unchanged.

## Suggested commit message

`Remove Amazon Bedrock provider integration`
