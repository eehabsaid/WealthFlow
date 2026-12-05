# Task 20261112-142254-explain-how-emailtemplateservi
Goal: Explain how EmailTemplateService.ensure_defaults seeds templates and which languages it covers.
Status: ANSWERED

## Answer (no file changes were made)
EmailTemplateService.ensure_defaults (core/services/shared/email_template_service.py) seeds templates as follows: (1) It discovers available languages by globbing static/i18n/*.json (_available_languages), so it covers exactly the languages that have a locale JSON file there — e.g. 'en', 'ar', etc. (the stems of those files), and loads each into a locale_map. (2) For each entry in EMAIL_TEMPLATE_DEFINITIONS (core/authentication/emails/auth_emails/templates_config.py) — the three templates welcome_email, email_verification, password_reset, each carrying subject_key, body_key and description_key — it calls EmailTemplate.objects.get_or_create(key=...) to get-or-create the row. (3) For every language it looks up the three i18n keys in that language's JSON and merges the values into the row's subject_translations / body_translations / description_translations dicts, but only when a value exists and the language is not already present (existing translations are never overwritten). (4) If anything changed, it saves with update_fields limited to the three translation fields plus updated_at. The method is idempotent and is invoked automatically by list_templates and update_template before they run.

## Work done

## Files changed (exact state)
- none

## Verification
Not applicable: no files were changed.

## Not run / open issues
- Browser E2E, real model quality and anything not listed above as PASSED were not verified by this run.

Tokens (as reported by the provider): in 20751, out 779
