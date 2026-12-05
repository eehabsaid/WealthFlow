# Task 20261112-090959-explain-how-backup-serializer-
Goal: Explain how backup_serializer orders models to avoid foreign-key violations during backup.
Status: ANSWERED

## Answer (no file changes were made)
backup_serializer avoids foreign-key violations by using a single, hand-maintained explicit ordering list rather than computing a dependency graph. In core/services/backup_serializer/export_order.py, get_model_export_order() returns an ordered list of (prefix, Model, natural_key_field) tuples. Both the backup export (manage.py backup_data) and the restore (manage.py restore_data) walk this exact same list in sequence, so tables are always written and re-created in dependency order.

Key mechanisms:
1. Parents before children: each model is placed after every model it references. Examples from the list: ContentType (00) → Group/User/Permission (01-02e) → Currency (03) → Bank (04) → Company (05) → settings models (06-10b) → UserProfile (11) → expense/budget models → FixedAsset before its type-specific detail models (AssetMortgage 32, VehicleDetails 34, GoldDetails 37, etc.) → Scenario (55) before ScenarioEvent (56) → Plan (61) before PlanPrice (62) → Subscription (63), Invoice (64) → Role (66) before RolePermission (67) and UserRole (68). Because a child is only ever serialized/restored after all of its parents exist, no FK points at a missing row.

2. Natural-key restore for id-sensitive tables: some rows are restored by a stable natural key instead of primary key so links stay valid across databases whose auto-increment ids differ. The list encodes this with the natural_key_field element, e.g. ContentType (None, restored by app_label/model), Group ("name"), User ("username"), Permission (None, by codename), and the auth through-tables (Group.permissions.through, User.groups.through, User.user_permissions.through). The in-code comment explicitly notes that ContentType/Permission must be restored by natural key because their ids differ between databases and a pk-preserving restore would corrupt permission links.

3. Explicit through-table entries: Django M2M intermediary models are listed directly (e.g. 02c/02d/02e) so they are restored in the right slot between their parent tables.

4. Coverage guarantee: the order is a closed list, so a newly added model is NOT backed up until someone adds a tuple here; core/tests/system/test_backup_coverage.py fails when a model is missing, forcing the addition (plus a round-trip test).

In short: correctness comes from a manually maintained topological order (parents first, children later) shared by export and restore, combined with natural-key restoration for the id-volatile auth/permission tables — so every FK target already exists by the time its referencing row is written.

## Work done

## Files changed (exact state)
- none

## Verification
Not applicable: no files were changed.

## Not run / open issues
- Browser E2E, real model quality and anything not listed above as PASSED were not verified by this run.

Tokens (as reported by the provider): in 17705, out 832
