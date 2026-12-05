# Task 20261112-142710-explain-how-classify-in-core-s
Goal: Explain how classify in core/services/account/scope.py decides how a model is treated in an account export.
Status: ANSWERED

## Answer (no file changes were made)
classify(model) in core/services/account/scope.py (lines 50-56) assigns each model to exactly one of four buckets, and that bucket decides how the model is handled in an account export:

1. **"global"** — if the model's class name is in the GLOBAL_MODELS set (platform-shared tables like ContentType, ExchangeRate, GoldPrice, Plan, Role, AIPromptCategory, etc.) or in EXCLUDED_SECRET_MODELS (AuthToken, login secrets). Global tables are shared platform data, so they are never included in a user's export (and never deleted per account).

2. **"special"** — if the name is in SPECIAL_MODELS: User, Document, CurrencyExchange, plus the four django-axes models (AccessAttempt, AccessAttemptExpiration, AccessFailureLog, AccessLog). These are user-specific but not reachable by a simple owner/user FK (e.g. Document uses a GenericFK, axes rows are keyed by username), so they get hand-written row-selection logic in owned_queryset() (lines 74-81): User → just that row; Document → _document_q(user) (FixedAsset-owned docs or uploaded_by); CurrencyExchange → rows touching the user's balances; axes → matched by username.

3. **"owned"** — if neither of the above, it runs _owner_path(model) (lines 32-47), which first looks for a direct owner/user FK to User, then walks concrete FKs to parent models up to depth 3 (avoiding self-refs and cycles) to find a parent that has such an FK (e.g. asset__owner, rule__owner). If a path is found the model is "owned" and its export rows are selected with model.objects.filter(**{path: user}) (line 73).

4. **"unclassified"** — if no owner path exists; owned_queryset() returns model.objects.none() (line 82), so the model contributes no rows. The module docstring notes core/tests/account/test_scope_coverage.py fails when a model in the backup export order isn't covered, forcing every new model to be explicitly owned, special, or global.

This same classification drives "export my data" and "delete my account" (via owned_queryset), so the two can't disagree. Note the ordering matters: the global/secret check comes first, so even a model with an owner FK would be treated as global if listed in GLOBAL_MODELS.

## Work done

## Files changed (exact state)
- none

## Verification
Not applicable: no files were changed.

## Not run / open issues
- Browser E2E, real model quality and anything not listed above as PASSED were not verified by this run.

Tokens (as reported by the provider): in 9749, out 620
