# Task 20261112-104134-explain-what-happens-to-certif
Goal: Explain what happens to certificate interest history if a certificate's status is changed to inactive mid-period.
Status: ANSWERED

## Answer (no file changes were made)
If a certificate's status is changed to inactive (anything other than exactly "active") mid-period, here's what happens, based on the code:

1. **No new interest is posted for it.** The interest run's eligibility check (`DateCalculationMixin._is_eligible` in `core/services/certificate/certificate_interest_service/date_helpers.py`) returns False for any status that isn't literally "active" (case-insensitive). An ineligible certificate is skipped entirely, so no `BankCertificateInterestHistory` row is created for its next due date, even if that due date falls within the period it was active. There is no proration: the period's interest is simply not recorded (and nothing is retroactively removed either).

2. **Existing interest history rows are untouched.** `BankCertificateInterestHistory` (in `core/models/certificate/interest_history.py`) is linked to the certificate via a plain FK with `on_delete=CASCADE` — changing status fires no signals on the history model, so previously posted interest rows remain exactly as they were. They still count in any history lookups and the certificate's `last_interest_posted_date` is preserved.

3. **The certificate's principal drops out of the balance sheet.** The `post_save` signal on `BankCertificate` (`handle_certificate_save` in `core/models/certificate/balance_sync.py`) calls `_sync_certificate_balance(bank_id, currency_id)`, which sums only certificates where `_is_certificate_active` is true. Once inactive, the certificate's amount no longer contributes; if it was the only active certificate for that bank+currency, the matching `certificate`-type `BalanceEntry` is deleted (`total_amount` falls to 0). If other active certificates remain, the entry's amount is just reduced.

4. **Status-change saves are otherwise a no-op for cash deduction.** Per the notes in `certificate_balance_deduction_service.py`, a pure status change (e.g. Active -> Closed/inactive) doesn't re-run the principal deduction against the cash balance entry — only amount changes do.

In short: mid-period deactivation stops all *future* interest postings for that certificate (no partial-period interest is issued), leaves all already-posted interest history intact, and immediately removes the certificate's principal from the aggregated certificate BalanceEntry via the balance-sync signal.

## Work done

## Files changed (exact state)
- none

## Verification
Not applicable: no files were changed.

## Not run / open issues
- Browser E2E, real model quality and anything not listed above as PASSED were not verified by this run.

Tokens (as reported by the provider): in 28938, out 910
