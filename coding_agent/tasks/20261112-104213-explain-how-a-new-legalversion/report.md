# Task 20261112-104213-explain-how-a-new-legalversion
Goal: Explain how a new LegalVersion becomes the one users are shown, and what require_reconsent actually triggers.
Status: ANSWERED

## Answer (no file changes were made)
How a new LegalVersion becomes the one users see, and what require_reconsent triggers:

1) Publishing: A sysadmin posts to LegalTextListView (core/views/settings/legal_text_views.py) → publish_version() in core/services/legal/publish.py creates a new LegalVersion row (label, content, require_reconsent, created_by). There is no 'active' flag or pointer — the current version is simply the newest row. LegalVersion.Meta.ordering is ['-created_at', '-id'], and content.py's _latest() does exactly that: LegalVersion.objects.order_by('-created_at','-id').first(). So the moment the new row is created, it becomes current for everyone, instantly, with no extra step.

2) What users are shown: get_document() in core/services/legal/content.py resolves the text per (lang, doc). _current_snapshot() reads the DB on every call (deliberately not cached, so a rollback/flush or another worker sees fresh data) and returns (label, require_reconsent, pk, content). For each language/doc it tries override_document() on the newest row's content; anything missing or blank falls back to the built-in i18n text (static/i18n/<lang>.json, legal_* keys). So a new version only overrides the sections it actually contains; an empty table means 'use the built-in text' (label LEGAL_VERSION).

3) require_reconsent: it is a per-version flag meaning 'ask every account to accept this version again'. It does NOT change which text is shown — only the consent prompt. The logic is in core/services/legal/consent.py:
   - needs_reconsent(profile): returns False unless the CURRENT (newest) version has require_reconsent=True AND profile.terms_version != current label. Accounts keep the terms_version they accepted at signup (set in registration_mixin.py); a later version only re-asks if it was published with the flag, and only until they accept it. If a newer version is published WITHOUT the flag, no one is re-prompted even if their terms_version is older.
   - accept_current(profile): sets profile.terms_version = current label and terms_accepted_at = now, clearing the prompt.

4) The trigger in practice: GET /api/legal/consent/ (LegalConsentView) returns {required: needs_reconsent(profile), version, accepted_version}. The frontend static/js/app/legal_consent.js checks it after login; if required is true it renders a blocking modal (legalConsentOverlay) with 'I accept', which POSTs to /api/legal/consent/ → accept_current(). Until then the user can't proceed, and the check re-runs on each login until terms_version matches the current label.

In short: newest row = current version (ordering by -created_at/-id); require_reconsent only gates a one-time blocking accept dialog per account, recorded as UserProfile.terms_version/terms_accepted_at, and stops being required once that account's terms_version equals the current label.

## Work done

## Files changed (exact state)
- none

## Verification
Not applicable: no files were changed.

## Not run / open issues
- Browser E2E, real model quality and anything not listed above as PASSED were not verified by this run.

Tokens (as reported by the provider): in 54228, out 1068
