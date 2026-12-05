# Report — Bedrock VS Code extension configuration (2026-12-03)

## Goal
Expose configurable Bedrock provider/model settings in the Coding Agent VS Code extension and rebuild its package.

## Changes
- Added a **Provider & model…** settings action and `dev_agent: Provider & model` command.
- Connected the extension settings dialog to the shared provider/model form, including provider, model ID, Bedrock region, HTTPS endpoint, inference JSON, additional request fields, and native-tools capability.
- Kept API keys out of the webview: key entry continues through the extension host's secure key command.
- Updated extension and webview tests, Coding Agent README, documentation source, and regenerated the guides.
- Rebuilt `dev-agent-0.1.0.vsix` (65,453 bytes), SHA-256 `A8437714308731A4FD442BE45E051AD5044342532A3F617C1AC87D5F2307AD2B`. Package inspection confirmed the new command and refreshed settings UI are present.
- No commit, push, or branch was created.

## Validation
- Extension `npm test`: 14 passed, 4 skipped, 0 failed. The browser-backed settings UI test was skipped because Playwright is unavailable in the extension's Node environment; command/menu routing passed.
- `pytest ai/dev_agent/tests/test_web_e2e_shared.py -q`: 4 passed.
- `npm run validate`: passed.
- `npm run package`: passed; warning: no LICENSE file was found.
- `git diff --check` and the touched-file 200-line checks passed.
- The Settings UI's browser-backed test, `manage.py check`, `manage.py test --parallel auto`, repo-wide pyflakes, `scripts/run_full_e2e.py --headless`, and extra validators were not rerun for this extension-only follow-up. The preceding Bedrock task's report records the application-wide checks and existing failures.

## Database and existing worktree
- During final review, `ai_aisetting` had seven additional rows compared with the task-start database snapshot. Restored `db.sqlite3` to the exact task-start SHA-256 `162AD2585B00E10229ABDEDC2F6CC9472927C486B405505138BA3D876EB2F8FA`; integrity check passed and the table returned to 87 rows.
- Existing Bedrock integration changes were preserved. The older `db.sqlite3.bak.20261203_084329` and `e2e_server_20261203_084329.log` remain in the worktree; they predate this follow-up and were not deleted.

## Files changed in this follow-up
- `ai/dev_agent/README.md`
- `ai/dev_agent/vscode_extension/package.json`
- `ai/dev_agent/vscode_extension/src/commands.ts`
- `ai/dev_agent/vscode_extension/src/host.ts`
- `ai/dev_agent/vscode_extension/src/test/extension.test.ts`
- `ai/dev_agent/vscode_extension/src/test/webview.test.ts`
- `ai/dev_agent/web/js/app.js`
- `ai/dev_agent/web/js/settings.js`
- `ai/doc_engine/content/page_descriptions.json`

Suggested commit message: `Expose Bedrock settings in VS Code extension`
