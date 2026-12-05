# Task 20261113-063717-explain-how-is-encrypted-and-i
Goal: Explain how is_encrypted and is_masked in ai/services/credential_encryption.py tell stored secrets apart.
Status: ANSWERED

## Answer (no file changes were made)
The two helpers in ai/services/credential_encryption.py distinguish stored secrets by the marker each storage form carries, both returning False for None/non-str input:

- is_encrypted(value) (line 72): returns True when the string starts with the ENC_PREFIX constant 'enc:' (line 23). This is the at-rest form produced by encrypt_credential() (line 86), which stores 'enc:<Fernet ciphertext>'. decrypt_credential() (line 103) relies on this check: anything not prefixed is treated as unencrypted legacy plaintext and returned as-is, so a plain stored key can still be read back.

- is_masked(value) (line 79): returns True when the string contains MASK_SYMBOL '••••' (line 24). This is the display-only form produced by mask_credential() (line 126), which replaces the secret with '••••' plus optionally the last 4 characters (e.g. '••••1a2b') so the UI can show what a key ends with without exposing it. Unlike is_encrypted, matching is a substring check ('in value'), not a prefix.

Together they let callers tell the three states apart: an 'enc:'-prefixed value is recoverable ciphertext (decryptable), a '••••' value is an irreversibly redacted display placeholder (must not be decrypted or re-saved as a live key), and anything else is legacy plaintext. Both predicates are also used as guards: encrypt_credential() returns the input unchanged if it is already encrypted or masked (line 95), and mask_credential() short-circuits on an already-masked value (line 136).

## Work done

## Files changed (exact state)
- none

## Verification
Not applicable: no files were changed.

## Not run / open issues
- Browser E2E, real model quality and anything not listed above as PASSED were not verified by this run.

Tokens (as reported by the provider): in 6649, out 417
