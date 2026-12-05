# Task 20261112-090514-explain-how-a-bank-account-is-
Goal: Explain how a bank account is linked to multiple certificates.
Status: ANSWERED

## Answer (no file changes were made)
A bank account is linked to certificates through a one-to-many ForeignKey. `BankCertificate.bank` (core/models/certificate/bank_certificate.py, lines 15-21) is a ForeignKey to `Bank` with `related_name="certificates"` and `on_delete=models.SET_NULL` (nullable). This means one `Bank` row can have many `BankCertificate` rows, but each certificate points to exactly one bank. You can fetch all certificates for an account via `bank.certificates.all()`, and a certificate's account via `certificate.bank`. The link is soft: deleting a bank sets `bank_id` to NULL rather than deleting certificates, and certificates can exist without a bank (`null=True, blank=True`). `to_dict()` exposes `bank_id`/`bank_name`, and the model's ordering includes `bank__name`.

## Work done

## Files changed (exact state)
- none

## Verification
Not applicable: no files were changed.

## Not run / open issues
- Browser E2E, real model quality and anything not listed above as PASSED were not verified by this run.

Tokens (as reported by the provider): in 11116, out 336
