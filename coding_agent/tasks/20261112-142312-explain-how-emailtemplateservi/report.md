# Task 20261112-142312-explain-how-emailtemplateservi
Goal: Explain how EmailTemplateService.render_preview fills in a template's placeholders.
Status: ANSWERED

## Answer (no file changes were made)
EmailTemplateService.render_preview(cls, subject, body, context) (core/services/shared/email_template_service.py, lines 75-81) does not perform the substitution itself. It imports AuthWorkflowService from core/services/shared/auth_workflow_service (a compatibility shim that re-exports AuthWorkflowService from core.authentication.services) and returns a dict {"subject": AuthWorkflowService.replace_placeholders(subject, context), "body": AuthWorkflowService.replace_placeholders(body, context)}.

The actual placeholder filling happens in AuthWorkflowService.replace_placeholders (core/authentication/services/auth_service/shared_mixin.py, lines 28-29), which is a one-line wrapper around the module-level replace_placeholders in core/authentication/emails/auth_emails/body_builder.py (lines 8-12):

    def replace_placeholders(text: str, context: dict) -> str:
        out = str(text or "")
        for key, value in (context or {}).items():
            out = out.replace(f"{{{{{key}}}}}", str(value or ""))
        return out

So the mechanism is simple string replacement:
1. The template text (subject and body are handled independently) is coerced to a string.
2. For every key/value pair in the context dict, every literal occurrence of the double-brace token {key} (i.e. "{" + key + "}") is replaced with str(value or "").
3. Keys not present in the context are left as-is in the output, and a None/empty value is replaced with an empty string.

There is no templating engine (no Django Template, no format()): it is a direct str.replace loop over the context keys, applied to the subject and the body separately, and the results are returned as a dict without writing anything back to the EmailTemplate model.

## Work done

## Files changed (exact state)
- none

## Verification
Not applicable: no files were changed.

## Not run / open issues
- Browser E2E, real model quality and anything not listed above as PASSED were not verified by this run.

Tokens (as reported by the provider): in 19775, out 637
