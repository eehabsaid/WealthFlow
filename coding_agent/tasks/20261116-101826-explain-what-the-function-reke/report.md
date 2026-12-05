# Task 20261116-101826-explain-what-the-function-reke
Goal: Explain what the function `rekey_all` in `ai/services/credential_rekey.py` does and when it is called. Answer only; do not plan or change anything.
Status: ANSWERED

## Answer (no file changes were made)
`rekey_all` (ai/services/credential_rekey.py:25) migrates stored encrypted credentials to the current encryption key. It works as follows:

1. Determines the old Fernet key — the one derived from the given `old_secret`, or the default SECRET_KEY-derived fallback when `old_secret` is None — and the new key from `get_fernet_key()` (the private WEALTHFLOW_AI_ENCRYPTION_KEY). If both keys are identical it returns immediately with `same_key: True`.
2. Scans every row whose `value` starts with the `enc:` prefix across the credential stores: the `AISetting` model plus any models listed in `settings.AI_EXTRA_CREDENTIAL_MODELS` (e.g. `core.AppSettings`, which holds Paymob secrets).
3. For each row: if it already decrypts with the new key it is counted as `already_current` and left alone; otherwise it tries the old key — if that fails the row is listed in `unreadable` and never touched; if the old key reads it, the row is re-encrypted with the new key and saved (only when `apply=True`) and counted in `rewritten`.
4. Returns a dict with `rewritten`, `already_current`, `unreadable`, `same_key`, and `applied`.

When it is called: it is invoked by the management command `ai/management/commands/rekey_ai_keys.py` (`manage.py rekey_ai_keys`, with `--apply` to actually write changes; without it the command is a dry run). This is the operator step after setting a private `WEALTHFLOW_AI_ENCRYPTION_KEY` on a server whose stored keys were still encrypted with the default server key — the UI also surfaces this instruction via the `ai_default_key_warning` setting notice. It is not called at runtime by any view or service, only by that management command (and by the tests in `ai/tests/test_credential_rekey.py`).

## Work done

## Files changed (exact state)
- none

## Verification
Not applicable: no files were changed.

## Not run / open issues
- Browser E2E, real model quality and anything not listed above as PASSED were not verified by this run.

Tokens (as reported by the provider): in 9786, out 510
