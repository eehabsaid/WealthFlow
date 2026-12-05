# Task 20261112-104535-explain-how-core-models-permis
Goal: Explain how core/models/permissions.py's Role and UserRole decide which settings tabs a non-owner user can see.
Status: ANSWERED

## Answer (no file changes were made)
In this app, Role/UserRole don't decide settings-tab visibility by themselves — they only store permission keys. The flow for a non-owner (non-sysadmin) user is:

1. Storage: A Role is a named bundle of keys. Each key lives in a RolePermission row (role + key, unique). UserRole links a user to a role (unique user+role). A user can have several roles.

2. Resolution: effective_permission_keys(user) in core/authentication/utils/auth_utils.py (lines 26–47) computes the user's access. For a non-sysadmin it takes the UNION of all RolePermission keys across every role the user has (RolePermission.objects.filter(role__user_roles__user=user)), then applies per-user PagePermission overrides on top: granted=True adds a key, granted=False removes one. Overrides always win in either direction.

3. Settings tabs: settings tabs are part of the same unified permission-key namespace (see the PagePermission docstring in core/models/permissions.py). The settings views use this set — core/views/settings/settings_access.py builds self.permissions = effective_permission_keys(user) for non-sysadmins and only exposes tabs whose key is in that set. get_user_allowed_pages() returns the same keys in canonical order for the frontend nav.

So a non-owner sees exactly those settings tabs whose key appears in the union of their roles' RolePermission rows, minus any PagePermission row with granted=False, plus any with granted=True. The owner/sysadmin (profile.is_sysadmin) bypasses all of this and gets every grantable key unconditionally.

## Work done

## Files changed (exact state)
- none

## Verification
Not applicable: no files were changed.

## Not run / open issues
- Browser E2E, real model quality and anything not listed above as PASSED were not verified by this run.

Tokens (as reported by the provider): in 15959, out 559
