# Task 20261112-142607-explain-how-clear-cache-in-cor
Goal: Explain how clear_cache in core/services/legal/content.py is used and when the cache is rebuilt.
Status: ANSWERED

## Answer (no file changes were made)
clear_cache in core/services/legal/content.py (line 52) is a no-op: its body is empty and the docstring says it is "kept so existing callers keep working (nothing is cached)". Callers still invoke it — core/services/legal/publish.py calls it inside publish_version() after creating a LegalVersion row (line 67), and tests in core/tests/legal/test_legal_text.py call it in fixtures/tests (including test_clear_cache_is_a_harmless_noop). There is nothing to rebuild: the module no longer caches the database state. Every public accessor (current_label, current_requires_reconsent, current_version_id, get_document, get_editor_payload) goes through _current_snapshot(), which queries LegalVersion.objects.order_by("-created_at", "-id").first() on each call, so new/changed rows are always visible immediately (this is verified by test_direct_db_changes_are_visible_without_clear_cache). The only real cache left is @lru_cache on _i18n(lang), which memoizes the static i18n JSON files, not DB content. So: clear_cache is a legacy compatibility stub, called after publishing, and no cache rebuild is ever triggered because none exists.

## Work done

## Files changed (exact state)
- none

## Verification
Not applicable: no files were changed.

## Not run / open issues
- Browser E2E, real model quality and anything not listed above as PASSED were not verified by this run.

Tokens (as reported by the provider): in 15357, out 471
