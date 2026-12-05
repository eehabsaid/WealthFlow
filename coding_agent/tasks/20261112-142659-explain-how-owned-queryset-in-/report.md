# Task 20261112-142659-explain-how-owned-queryset-in-
Goal: Explain how owned_queryset in core/services/account/scope.py finds the records a user owns.
Status: ANSWERED

## Answer (no file changes were made)
`owned_queryset` (core/services/account/scope.py:69) first classifies the model with `classify()`. For most models it returns 'owned' when `_owner_path(model)` finds an ownership path: that helper walks the model's fields looking for a direct `owner` or `user` FK to `User`, and if none exists it recursively (up to depth 3, cycle-safe) follows other concrete FKs to a parent model that does (e.g. `asset__owner`), returning a `__`-joined lookup string. `owned_queryset` then simply filters with `model.objects.filter(**{that_path: user})`, so the user only sees rows reachable through that owner chain. Special cases are handled explicitly: `User` → the user's own row; `Document` → rows whose GenericFK points at one of the user's `FixedAsset` rows or whose `uploaded_by` is the user; `CurrencyExchange` → rows where `user`, `from_balance__owner` or `to_balance__owner` is the user; django-axes tables → rows keyed by the user's username (via `_axes_queryset`). Global tables (plans, rates, roles, etc.) and anything unclassified fall through to `model.objects.none()`. So a user's owned records are exactly those reached through a direct or parent-mediated `owner`/`user` FK, plus the documented special cases, while shared platform tables always yield an empty queryset.

## Work done

## Files changed (exact state)
- none

## Verification
Not applicable: no files were changed.

## Not run / open issues
- Browser E2E, real model quality and anything not listed above as PASSED were not verified by this run.

Tokens (as reported by the provider): in 8308, out 390
