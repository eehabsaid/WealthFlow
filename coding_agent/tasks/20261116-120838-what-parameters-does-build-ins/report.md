# Task 20261116-120838-what-parameters-does-build-ins
Goal: What parameters does `build_instance_kwargs` in `core/services/restore/instance_builder.py` take, what does it return, and what happens on bad input? Answer only; do not plan or change anything.
Status: ANSWERED

## Answer (no file changes were made)
build_instance_kwargs(row: dict, field_map: dict, model_class, username_cache: dict[str, UserModel]) -> dict.

Parameters:
- row: the raw JSON row (dict) for one model instance; may include extra hint keys like "_content_type_label", "__<fk>__username", "__<fk>__perm", "__<fk>__group".
- field_map: mapping of field attname -> Django Field object for the model.
- model_class: the model class (accepted but actually unused in the body — only field_map drives the logic).
- username_cache: a shared dict cache mapping username -> User (or None) used to resolve User FKs without repeated queries.

Return: a dict of kwargs suitable for Model(**kwargs) or update_or_create(defaults=…), with:
- each field coerced via coerce_field(field, row.get(attname)) (dates, datetimes, decimals, binary);
- content_type_id resolved from the "_content_type_label" hint (None if the content type no longer exists);
- User FK *_id fields resolved via "__<fk>__username" hints (pk of the found User, or None if not found);
- other FKs resolved via _resolve_natural_hints using "__<fk>__perm" (app_label.model.codename, None on ValueError or Permission.DoesNotExist) or "__<fk>__group" (first matching Group pk, or None).

On bad input it degrades gracefully rather than raising: missing fields become None (row.get), unknown content types -> None, missing users -> cached None, malformed perm hints (split failure) or nonexistent Permission -> None, missing groups -> None. It does not validate the shape of row/field_map and would raise only for genuine Python errors (e.g. KeyError/TypeError from unexpected types); model_class is never touched, so an invalid model_class has no effect.

## Work done

## Files changed (exact state)
- none

## Verification
Not applicable: no files were changed.

## Not run / open issues
- Browser E2E, real model quality and anything not listed above as PASSED were not verified by this run.

Tokens (as reported by the provider): in 5888, out 471
