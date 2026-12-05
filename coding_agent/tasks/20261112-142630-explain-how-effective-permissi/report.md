# Task 20261112-142630-explain-how-effective-permissi
Goal: Explain how effective_permission_keys computes a user's permissions from their roles.
Status: ANSWERED

## Answer (no file changes were made)
effective_permission_keys(user) (core/authentication/utils/auth_utils.py:26-47) works in three steps: (1) Guard — if user is None or not is_authenticated it returns an empty set. (2) Sysadmin shortcut — if user_is_sysadmin(user) is true it returns set(grantable_permission_keys()), i.e. every grantable key, without consulting any role or override rows. (3) Regular users — it collects the UNION of all permission keys granted through the user's roles with a single query: RolePermission.objects.filter(role__user_roles__user=user).values_list(

## Work done

## Files changed (exact state)
- none

## Verification
Not applicable: no files were changed.

## Not run / open issues
- Browser E2E, real model quality and anything not listed above as PASSED were not verified by this run.

Tokens (as reported by the provider): in 16846, out 300
