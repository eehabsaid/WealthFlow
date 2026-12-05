# Task 20261112-091150-explain-how-permissions-py-enf
Goal: Explain how permissions.py enforces owner-based tenancy across models.
Status: ANSWERED

## Answer (no file changes were made)
Neither permissions.py in this repo enforces owner-based tenancy across models — that's a different mechanism. There are two files named permissions.py:

1. **core/models/permissions.py** (119 lines) — this is role-based access control (RBAC), not tenancy. It defines `PagePermission` (per-user grant/revoke overrides on permission keys), `Role` (admin-defined bundles of keys), `RolePermission`, and `UserRole` (many-to-many user↔role). These gate *which pages/settings tabs a user of the account can see*, with per-user overrides winning over role grants (see `effective_permission_keys()` in core/authentication/utils/auth_utils.py). No `owner` FK, no cross-model data isolation here.

2. **ai/services/tools/permissions.py** (85 lines) — this gates *AI tool execution* into tiers `read` / `execute` / `modify` (`tool_allowed_at_tier`, `resolve_granted_tier`). It reads `ai_permission_tier` / legacy `ai_read_only` from `AISetting` per user. Again, no owner-FK tenancy; it decides whether the AI may run a given tool, not whose rows it can touch.

Owner-based tenancy is enforced elsewhere: every user-owned row carries an `owner` FK, and queries are scoped with `Model.objects.filter(owner=request.user)` or the helpers in **core/validators/ownership.py** (`_owned_queryset`, `_owned_object_or_404`, `_child_owned_*`), with child rows inheriting ownership through their parent (e.g. `company__owner`). Views start with `_api_auth_required(request)`, and staff/superuser get no bypass. So the RBAC `permissions.py` files layer *feature access* on top of the owner-FK + ownership-validator tenancy model, rather than implementing tenancy themselves.

## Work done

## Files changed (exact state)
- none

## Verification
Not applicable: no files were changed.

## Not run / open issues
- Browser E2E, real model quality and anything not listed above as PASSED were not verified by this run.

Tokens (as reported by the provider): in 28591, out 1000
