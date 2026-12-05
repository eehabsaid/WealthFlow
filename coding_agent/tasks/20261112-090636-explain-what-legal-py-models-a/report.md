# Task 20261112-090636-explain-what-legal-py-models-a
Goal: Explain what legal.py models and how it's used elsewhere in the app.
Status: ANSWERED

## Answer (no file changes were made)
core/models/legal.py models LegalVersion — the app's editable Privacy Policy / Terms of Service text, stored as one row per published version. Fields: label (unique, e.g. "2026-10-draft-1"), content (JSONField holding {lang: {doc: {title, sections:[{title, body}]}}} for doc in terms/privacy), require_reconsent (bool, whether existing accounts must re-accept), created_at, and created_by (FK to User, SET_NULL). Meta orders by -created_at, -id so the newest row is the current version and older rows are history. to_dict() serializes it, optionally including content.

How it's used elsewhere:
- core/services/legal/ is the business layer over this model: content.py resolves the current text (newest LegalVersion row via _latest(), falling back per language/doc to the built-in i18n text in static/i18n/<lang>.json legal_* keys, with the built-in label coming from core/authentication/legal.py's LEGAL_VERSION constant); publish.py validates and creates a new LegalVersion row (publish_version, LegalPublishError); consent.py decides who must re-accept (needs_reconsent) and records acceptance on UserProfile.terms_version / terms_accepted_at (accept_current).
- Public pages: core/authentication/views/legal_views.py (privacy_view / terms_view) render the current document server-side into templates/legal/privacy.html and terms.html, with data-i18n keys on built-in text so the auth language switcher works.
- Settings UI (sysadmin-only): core/views/settings/legal_text_views.py — LegalTextListView (GET editor payload + version list, POST publish), LegalTextDetailView (GET one version), LegalConsentView (GET whether re-consent is required, POST accept) — fronted by static/js/settings/legal/ (editor.js, render.js, retention.js).
- Signup ties in via core/authentication/services/auth_service/registration_mixin.py (imports current_label) so new users accept the current version at signup.
- It's also part of the backup export order (core/services/backup_serializer/export_order.py) and appears in account/investigation scope lists.
- Tests: core/tests/legal/test_legal_text.py (fallback/render, editor API, consent, snapshot-not-cached), core/tests/legal/test_operator_placeholders.py, and E2E tests/modules/legal.py.

In short: LegalVersion is a versioned, multi-language, multi-document store of legal text; the newest row is "current", the service layer (core/services/legal) adds i18n fallback, publishing, and consent tracking, and it's consumed by the public privacy/terms pages, the sysadmin Legal Text settings editor, and signup consent.

## Work done

## Files changed (exact state)
- none

## Verification
Not applicable: no files were changed.

## Not run / open issues
- Browser E2E, real model quality and anything not listed above as PASSED were not verified by this run.

Tokens (as reported by the provider): in 54378, out 1032
