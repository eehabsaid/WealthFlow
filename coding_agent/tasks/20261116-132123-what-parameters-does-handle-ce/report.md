# Task 20261116-132123-what-parameters-does-handle-ce
Goal: What parameters does `handle_certificate_pre_save` in `core/services/certificate/certificate_balance_deduction_service/handlers.py` take, what does it return, and what happens on bad input? Answer only; do not plan or change anything.
Status: ANSWERED

## Answer (no file changes were made)
handle_certificate_pre_save(sender, instance, **kwargs) — a Django pre_save signal handler.

Parameters:
- sender: the model class that emitted the signal (used to fetch the old row via sender.objects.get(pk=instance.pk)).
- instance: the certificate model instance being saved; the handler reads instance.bank_id, instance.currency_id, instance.owner, instance.amount, instance.status, and instance.pk.
- **kwargs: swallows the remaining signal arguments (e.g. raw, update_fields).

Return value:
- Always returns None (implicitly). Its only side effect besides validation is stashing a snapshot of the old held principal (old_bank_id, old_currency_id, old_held_amount, or None for a new row) on the instance under the attribute _cbs_old_snapshot, which handle_certificate_post_save later consumes and then deletes.

On bad input it does not return an error — it raises (so the save is blocked):
- CertificateBalanceMappingError ("There's no cash balance set up yet for this bank and currency...") if no cash BalanceEntry exists for (instance.bank_id, instance.currency_id, instance.owner) — checked by validate_balance_entry_exists in matching.py.
- CertificateInsufficientBalanceError ("The matching cash balance doesn't have enough funds to cover this certificate's amount...") if the matching cash entry cannot cover the principal to be held (held_amount(instance.amount, instance.status); 0 for a Closed certificate). For updates on the same bank/currency, the previously held amount from the old snapshot is added back first, so only the net delta must be covered — checked by validate_sufficient_balance.

Non-error edge cases: if instance.pk is set but the old row no longer exists (sender.DoesNotExist), the old snapshot is simply None. A closed certificate holds 0, so it never fails the sufficiency check.

## Work done

## Files changed (exact state)
- none

## Verification
Not applicable: no files were changed.

## Not run / open issues
- Browser E2E, real model quality and anything not listed above as PASSED were not verified by this run.

Tokens (as reported by the provider): in 10226, out 503
