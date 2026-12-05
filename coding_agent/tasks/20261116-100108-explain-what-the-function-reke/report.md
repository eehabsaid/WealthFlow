# Task 20261116-100108-explain-what-the-function-reke
Goal: Explain what the function `rekey_all` in `ai/services/credential_rekey.py` does and when it is called. Answer only; do not plan or change anything.
Status: ANSWERED

## Answer (no file changes were made)
rekey_all(old_secret=None, apply=False) in ai/services/credential_rekey.py re-encrypts every stored credential value that begins with the 'enc:' prefix (ENC_PREFIX) from the OLD encryption key to the CURRENT key. It computes old_key (the Fernet key derived from old_secret, or the SECRET_KEY-derived fallback when old_secret is None) and new_key (get_fernet_key()), and returns early with same_key=True if they're identical. It then scans all rows with value__startswith=ENC_PREFIX across AISetting plus any extra models listed in settings.AI_EXTRA_CREDENTIAL_MODELS. For each row: if it already decrypts with the new key it's counted as already_current and left alone; otherwise it tries the old key — if that fails the row is added to the 'unreadable' list and never touched; if it succeeds and apply=True the value is re-encrypted with the new key and saved (update_fields=['value']), counted in 'rewritten'. With apply=False it's a dry run that only reports. It returns a dict: {rewritten, already_current, unreadable, same_key, applied}.

When it's called: by the Django management command `manage.py rekey_ai_keys` (ai/management/commands/rekey_ai_keys.py), which invokes rekey_all(old_secret=options['old_key'], apply=options['apply']) — typically after setting a private WEALTHFLOW_AI_ENCRYPTION_KEY, to migrate existing encrypted AI provider keys / Paymob secrets / per-user keys to the new key. It's also exercised directly in ai/tests/test_credential_rekey.py. I did not run any tests or commands; this is a read-only explanation.

## Work done

## Files changed (exact state)
- none

## Verification
Not applicable: no files were changed.

## Not run / open issues
- Browser E2E, real model quality and anything not listed above as PASSED were not verified by this run.

Tokens (as reported by the provider): in 8884, out 443
