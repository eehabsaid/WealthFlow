# Task 20261112-090453-explain-how-certificate-intere
Goal: Explain how certificate interest is calculated and recorded.
Status: ANSWERED

## Answer (no file changes were made)
Certificate interest is calculated and recorded by `CertificateInterestService.synchronize()` (core/services/certificate/certificate_interest_service/__init__.py), typically run as a periodic job. The flow:

1. Eligibility (date_helpers.py `_is_eligible`): a certificate is eligible only if its status is 'active', it has both `issue_date` and `expiry_date`, and today falls between them (inclusive).

2. Due-date math (`_get_due_dates`): the frequency string (monthly=1, quarterly=3, semi-yearly=6, yearly=12 months, with several alias spellings) is looked up in `FREQUENCY_MONTHS`. Starting from the issue date, it walks forward period by period (`_add_months(issue_date, interval * period_index)`, clamping the day to the target month's last day) and collects every scheduled due date that is <= today and <= expiry_date and strictly after the last posted date. The 'last posted date' is the max of `certificate.last_interest_posted_date` and the max `posting_date` in the history table (pre-loaded per certificate in one aggregate query).

3. Target balance: interest is credited to a CASH `BalanceEntry` matching the certificate's bank + currency (pre-loaded in one query, `select_for_update`). If none exists it raises `matching_balance_entry_not_found`.

4. Recording: everything runs inside `transaction.atomic()` with `select_for_update()` locks on certificates and balance entries (to avoid double-posting races). For each due date it `get_or_create`s a `BankCertificateInterestHistory` row (unique per certificate+posting_date) storing `posting_date`, a `posting_period` label like 'monthly:2026-06-30', the `interest_amount` (a fixed per-period amount taken from `certificate.interest_value`, not computed from principal/rate), bank and currency. If new rows were created it updates `certificate.last_interest_posted_date` and adds `interest_amount * posted_count` to the cash `BalanceEntry.amount`, then saves it.

5. Result: a `CertificateInterestSyncResult` dataclass summarizing processed certificates, posted periods, and total interest posted.

Key points: the interest amount per period is a fixed value stored on the certificate (`interest_value`), not derived; recording is idempotent via the unique (certificate, posting_date) constraint; balances are always Decimal; and the balance update here is a direct service-level save rather than going through the expense balance helpers since it's an income-style credit. I have not run any tests or the scheduler to confirm runtime behavior.

## Work done

## Files changed (exact state)
- none

## Verification
Not applicable: no files were changed.

## Not run / open issues
- Browser E2E, real model quality and anything not listed above as PASSED were not verified by this run.

Tokens (as reported by the provider): in 17992, out 880
