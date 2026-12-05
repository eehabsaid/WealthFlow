# Task 20261113-063139-explain-how-get-speech-config-
Goal: Explain how get_speech_config in ai/services/speech/settings.py reads and masks the speech settings.
Status: ANSWERED

## Answer (no file changes were made)
get_speech_config(kind, include_secret=False) in ai/services/speech/settings.py works as follows:

1. Validation: it rejects any kind not in KINDS ("stt", "tts", "tts_ar") with ValueError.

2. Reading settings: each field is read via _get(f"{kind}_{field}", default), which calls AISetting.get(f"speech_{kind}_{field}", default, user=None) — i.e. global rows in the AISetting table (user=None). Fields read: enabled (default "false"), provider, endpoint, model, timeout (default "60"), voice, language (default "auto"), format.

3. Normalization: enabled is coerced to a bool by _truth (accepts true/1/yes/on, case-insensitive); timeout is clamped to an int in 1..300, falling back to 60 if unparseable.

4. Secret handling: the stored value of speech_{kind}_api_key is passed through decrypt_credential() — values prefixed "enc:" are Fernet-decrypted with a key derived from WEALTHFLOW_AI_ENCRYPTION_KEY (or the SECRET_KEY fallback); legacy unencrypted text is returned as-is; a decryption failure logs a warning and returns "". If include_secret is True, cfg["api_key"] gets the raw key; otherwise it gets mask_credential(raw_key), which replaces the value with "••••" plus the last 4 characters (or just "••••" if the key is ≤4 chars or empty). Two helper flags are always set: api_key_is_configured (bool of the raw key) and is_configured (endpoint and model both non-empty).

So the API key is stored encrypted at rest, decrypted in memory on read, and by default only the masked form is exposed to the caller.

## Work done

## Files changed (exact state)
- none

## Verification
Not applicable: no files were changed.

## Not run / open issues
- Browser E2E, real model quality and anything not listed above as PASSED were not verified by this run.

Tokens (as reported by the provider): in 17964, out 912
