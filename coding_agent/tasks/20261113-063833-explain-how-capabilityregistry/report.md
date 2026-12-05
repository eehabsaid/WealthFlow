# Task 20261113-063833-explain-how-capabilityregistry
Goal: Explain how CapabilityRegistry in ai/services/capability_registry.py registers and looks up capabilities.
Status: ANSWERED

## Answer (no file changes were made)
CapabilityRegistry (ai/services/capability_registry.py) is a class-level, read-only cache of capability descriptors. Registration: autodiscover() starts with the hard-coded _STATIC_CAPABILITIES list (4 built-in capabilities, each a dict with name/provided_by/consumes/used_by/inputs/outputs/description), then calls autodiscover_providers() (ai/services/providers/registry/__init__.py) and appends every capability list returned by each provider's get_capabilities() (non-list returns ignored, exceptions logged and skipped). It also extends the list with describe_capabilities() from ai.services.query_engine.registry for instant-answer capabilities. The merged list is stored on the class attribute _capabilities_cache and returned. Lookup: get_capabilities(search_term='', capability_name='') lazily calls autodiscover() if the cache is empty, then filters: capability_name keeps entries whose name contains it (case-insensitive); search_term does a substring match over the concatenated lowercase text of name, provided_by, consumes, used_by and description. It returns a dict with total_capabilities_registered (whole cache size), matching_results_count, the search term, and the filtered capabilities list. It never writes to the database.

## Work done

## Files changed (exact state)
- none

## Verification
Not applicable: no files were changed.

## Not run / open issues
- Browser E2E, real model quality and anything not listed above as PASSED were not verified by this run.

Tokens (as reported by the provider): in 18991, out 663
