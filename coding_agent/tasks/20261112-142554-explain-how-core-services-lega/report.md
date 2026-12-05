# Task 20261112-142554-explain-how-core-services-lega
Goal: Explain how core/services/legal/content.py decides current_requires_reconsent.
Status: ANSWERED

## Answer (no file changes were made)
core/services/legal/content.py decides current_requires_reconsent() by reading the database on every call. current_requires_reconsent() (line 60) simply returns element [1] of _current_snapshot(). _current_snapshot() (lines 43-49) calls _latest(), which fetches the most recent LegalVersion row ordered by -created_at, -id. If no row exists, it falls back to the constant tuple (LEGAL_VERSION, False, None, {}) — so reconsent is False and the label is the built-in LEGAL_VERSION from core/authentication/legal.py ("2026-10-draft-1"). If a row exists, it returns (row.label, row.require_reconsent, row.pk, row.content or {}), so the answer is the require_reconsent BooleanField on that latest LegalVersion row (default False in the model, core/models/legal.py:19). That flag is set when an admin publishes a version via core/services/legal/publish.py (publish_version(..., require_reconsent=...), also reachable from core/views/settings/legal_text_views.py). The docstring notes the deliberate choice to re-query the DB each call instead of caching: a process-level copy would outlive rolled-back/flushed rows in tests and be stale across workers in production. clear_cache() is a kept no-op because nothing is cached. So: latest LegalVersion row's require_reconsent flag, or False when no version has been published.

## Work done

## Files changed (exact state)
- none

## Verification
Not applicable: no files were changed.

## Not run / open issues
- Browser E2E, real model quality and anything not listed above as PASSED were not verified by this run.

Tokens (as reported by the provider): in 13572, out 499
