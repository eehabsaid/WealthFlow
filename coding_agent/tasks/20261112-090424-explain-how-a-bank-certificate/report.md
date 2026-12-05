# Task 20261112-090424-explain-how-a-bank-certificate
Goal: Explain how a bank certificate (CD) is modeled and how its maturity is tracked.
Status: ANSWERED

## Answer (no file changes were made)
A bank certificate (CD) is modeled as the `BankCertificate` model (`core/models/certificate/bank_certificate.py`), part of the `core/models/certificate/` package. Key fields: `owner`, `bank`, `currency`, `issue_date`, `expiry_date` (this is the maturity date), `amount` (Decimal 18,2), `interest_rate`, `interest_value`, `frequency`, `status` (default "Active"), `last_interest_posted_date`, and `notes`. Related models: `BankCertificateInterestHistory` (per-period posted interest, unique per certificate+posting_date) and `CertificateStatus` (admin-configurable lifecycle statuses).

Maturity tracking works as follows:
1. `expiry_date` on the certificate is the maturity date.
2. `CertificateAutomationService.close_matured_certificates()` (`core/services/certificate/certificate_automation_service.py`) runs through the shared scheduler (`core/services/shared/scheduler_service.py`, i.e. `python manage.py run_automation`): it selects certificates with `expiry_date__lte=today` and flips any still-"Active" ones to the owner's configured "Closed" status (falling back to "Closed"), inside a transaction with `select_for_update`.
3. Status drives balance sync: `core/models/certificate/balance_sync.py` wires pre/post save/delete signal receivers. `_is_certificate_active()` treats only status=="active" as counting. On every save/delete, `_sync_certificate_balance(bank_id, currency_id)` aggregates the `amount` of active certificates and `update_or_create`s a single `BalanceEntry` with `balance_type="certificate"` (titled "<Bank> Certificates Balance"); if the total hits zero it deletes that BalanceEntry. So when a certificate matures and is closed, the post_save signal removes its principal from the certificate balance entry.
4. A separate deduction service (`core/services/certificate/certificate_balance_deduction_service.py`, invoked from the pre_save/post_save/pre_delete receivers) handles deducting the principal from the matching cash balance entry when a certificate is purchased — pure status changes (Active→Closed) are a no-op there.
5. Interest posting respects maturity too: `core/services/certificate/certificate_interest_service/date_helpers.py` skips certificates whose status isn't active or whose `expiry_date` is in the past, and caps interest due dates at `expiry_date`.

Tests: `core/tests/certificates/test_certificate_automation.py` covers the maturing/close flow. Note: `BalanceEntry` sync here is certificate-domain-specific signal code (not the expense balance helpers), and amounts use Decimal in the model though the sync helper compares via `float()` sums.

## Work done

## Files changed (exact state)
- none

## Verification
Not applicable: no files were changed.

## Not run / open issues
- Browser E2E, real model quality and anything not listed above as PASSED were not verified by this run.

Tokens (as reported by the provider): in 62328, out 1114
