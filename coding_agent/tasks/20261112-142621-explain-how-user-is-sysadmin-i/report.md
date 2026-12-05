# Task 20261112-142621-explain-how-user-is-sysadmin-i
Goal: Explain how user_is_sysadmin in core/authentication/utils/auth_utils.py decides a user is a system administrator.
Status: ANSWERED

## Answer (no file changes were made)
user_is_sysadmin(user) in core/authentication/utils/auth_utils.py (lines 10-23) works as follows: 1) It first guards against an absent or unauthenticated user — if user is None or user.is_authenticated is falsy, it returns False. 2) Otherwise it imports AuthWorkflowService and calls AuthWorkflowService.get_profile(user) to fetch the user's profile fresh from the database, deliberately instead of using user.profile. The docstring explains why: Django's OneToOne reverse-accessor caches the related instance on the user object, so a stale profile fetched earlier (e.g. via get_or_create) could hide a sysadmin flag that was just granted. 3) It then returns bool(profile.is_sysadmin) — the user is a system administrator if and only if the fresh profile's is_sysadmin field is truthy. Notably, it is completely independent of Django's is_staff/is_superuser flags (per the docstring, which points to core/constants/roles.py). Downstream, effective_permission_keys() grants a sysadmin every grantable permission key without any role or PagePermission rows.

## Work done

## Files changed (exact state)
- none

## Verification
Not applicable: no files were changed.

## Not run / open issues
- Browser E2E, real model quality and anything not listed above as PASSED were not verified by this run.

Tokens (as reported by the provider): in 6090, out 295
