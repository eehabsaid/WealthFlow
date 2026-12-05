# Report — Amazon Bedrock provider integration (2026-12-03)

## Goal
Add independently configurable Amazon Bedrock providers to WealthFlow AI settings and Coding Agent settings, reusing each feature's secure credential storage and preserving existing providers.

## Changes
- Added a shared Bedrock Converse codec/provider with user-entered model IDs, AWS region and HTTPS endpoint validation, Bearer API-key authentication, optional model-specific JSON parameters, image handling, and opt-in native tools.
- Added global and per-user WealthFlow settings persistence, connection tests, masked/encrypted credentials, and localized provider controls in English, Arabic, French, and German.
- Added an independent Coding Agent adapter and settings for Bedrock region, endpoint, inference fields, tool capability, and the existing Coding Agent secret store.
- Added provider, credential, region/endpoint, payload, and UI tests. Updated Coding Agent and Settings documentation; regenerated the latest documentation guides and screenshots.
- No auth, CSRF, session, balance, salary, cash-flow, or billing code was changed. No commit, push, or branch was created.

## Validation
- Focused WealthFlow Bedrock/provider/security/documentation tests: 27 passed; split Bedrock application test package: 8 passed.
- Focused Coding Agent Bedrock tests: 4 passed. Full Coding Agent suite: 709 passed, 5 skipped.
- `manage.py check`: passed.
- `npm run format` and `npm run validate`: passed (ESLint, Stylelint, HTMLHint scanned 19 files with no errors, and Prettier).
- Changed-Python pyflakes passed; Pyright reported 0 errors, 0 warnings, 0 informations.
- New Bedrock Python files pass targeted Black/isort checks. All changed code files meet the 200-line limit; `git diff --check` passed.
- The full Django suite ran 2,631 tests: 2 unrelated financial forecast tests failed because both returned 13,000.0 for adjusted and baseline net worth; 2 tests were skipped. These protected forecast behaviors were not changed.
- Full E2E reported 325 passed and 4 unrelated CRUD failures/notices (Balance Transfer, Credit Card Payment, Card Renewal Fee, Bank Certificate CRUD). Both Bedrock UI assertions passed; this was not a clean E2E pass.
- Repo-wide Black/isort checks still report formatting/import-order issues across existing changed Python files; no sweeping formatting changes were applied. djLint failed with a Windows multiprocessing/pickle error. `npm audit` reported 9 advisories (4 moderate, 4 high, 1 critical); no dependency changes were made.

## Existing state and generated files
- `db.sqlite3` had a pre-existing modification at task start and its SHA-256 remains `162AD2585B00E10229ABDEDC2F6CC9472927C486B405505138BA3D876EB2F8FA`.
- Test-generated changes to `ai/knowledge/02_database_schema.md` and `ai/knowledge/MANIFEST.json` were restored.
- The E2E run left `db.sqlite3.bak.20261203_084329` and `e2e_server_20261203_084329.log` untracked. They were left in place rather than deleted without confirmation.

## Files changed
- `ai/constants.py`
- `ai/dev_agent/README.md`
- `ai/dev_agent/providers/bedrock.py`
- `ai/dev_agent/providers/registry.py`
- `ai/dev_agent/settings/store.py`
- `ai/dev_agent/tests/test_bedrock.py`
- `ai/dev_agent/tests/test_web_e2e_shared.py`
- `ai/dev_agent/vscode_extension/src/bridge.ts`
- `ai/dev_agent/web/js/settings.js`
- `ai/doc_engine/content/page_descriptions.json`
- `ai/integrations/ai_provider/__init__.py`
- `ai/integrations/ai_provider/factory.py`
- `ai/integrations/bedrock_provider/__init__.py`
- `ai/integrations/bedrock_provider/codec.py`
- `ai/integrations/bedrock_provider/config.py`
- `ai/integrations/bedrock_provider/provider.py`
- `ai/integrations/bedrock_provider/validation.py`
- `ai/tests/test_ai_multi_provider_providers.py`
- `ai/tests/test_ai_multi_provider_security.py`
- `ai/tests/test_bedrock_provider/__init__.py`
- `ai/tests/test_bedrock_provider/test_provider.py`
- `ai/tests/test_bedrock_provider/test_settings.py`
- `ai/views/settings/ai_connection_test_views.py`
- `ai/views/settings/ai_settings_get_helpers.py`
- `ai/views/settings/ai_settings_save_helpers.py`
- `ai/views/settings/ai_settings_views.py`
- `ai/views/settings/ai_user_settings_helpers.py`
- `ai/views/settings/ai_user_settings_views.py`
- `ai/views/settings/bedrock_settings.py`
- `static/i18n/ar.json`
- `static/i18n/de.json`
- `static/i18n/en.json`
- `static/i18n/fr.json`
- `static/js/settings/ai_advisor/connection_test.js`
- `static/js/settings/ai_advisor/my_settings.js`
- `static/js/settings/ai_advisor/provider_fields.js`
- `static/js/settings/ai_advisor/save_settings.js`
- `tests/modules/settings/__init__.py`
- `tests/modules/settings/ai_bedrock.py`

Suggested commit message: `Add configurable Bedrock AI providers`
