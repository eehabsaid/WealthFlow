# Task 20261113-063707-explain-how-get-fernet-key-in-
Goal: Explain how get_fernet_key in ai/services/credential_encryption.py chooses the encryption key.
Status: ANSWERED

## Answer (no file changes were made)
get_fernet_key (ai/services/credential_encryption.py, lines 27-46) resolves the Fernet key in three steps:
1. It reads the WEALTHFLOW_AI_ENCRYPTION_KEY environment variable (stripped). If set, it first checks whether the value is already a valid 32-byte urlsafe-base64 Fernet key (base64.urlsafe_b64decode succeeds and yields exactly 32 bytes); if so, the raw bytes are returned as-is.
2. If the env var is set but not a valid Fernet key (bad base64 or wrong length), it derives one by SHA256-hashing the env var string and urlsafe-base64-encoding the digest — so any arbitrary passphrase works.
3. If the env var is empty/unset, it falls back to Django's SECRET_KEY (getattr(settings, "SECRET_KEY", "wealthflow_default_fallback_secret_key")) and likewise returns base64.urlsafe_b64encode(hashlib.sha256(secret_key).digest()).
In short: explicit Fernet key from env > SHA256(env value) > SHA256(SECRET_KEY). A helper using_default_key() (lines 67-69) reports True while only the SECRET_KEY-derived fallback is in effect, and decrypt_credential logs a warning and returns "" if the key changed since encryption.

## Work done

## Files changed (exact state)
- none

## Verification
Not applicable: no files were changed.

## Not run / open issues
- Browser E2E, real model quality and anything not listed above as PASSED were not verified by this run.

Tokens (as reported by the provider): in 6743, out 358
