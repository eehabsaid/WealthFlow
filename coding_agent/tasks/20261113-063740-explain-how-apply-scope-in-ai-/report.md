# Task 20261113-063740-explain-how-apply-scope-in-ai-
Goal: Explain how apply_scope in ai/services/domain_scope.py limits the AI to a domain.
Status: ANSWERED

## Answer (no file changes were made)
apply_scope (ai/services/domain_scope.py, lines 48–61) enforces the domain boundary on the messages the model receives, rather than trusting the model to stay in scope:

1. Strict domains only (BUSINESS or APP, the keys of the _NOTE table). For these it first handles the App domain: if the first message is a system message, it truncates its content at the CONTEXT_MARKER (imported from ai/views/ai_chat/chat_pipeline/retrieve.py) with `partition(CONTEXT_MARKER)[0]`. That marker separates the app-context documentation from the user's personal data block, so in the App domain everything after the marker — the user's balances/expenses/figures — is deleted, leaving nothing the model could quote. The BUSINESS domain keeps that data block, which is its allowed material.
2. It then appends one new system message built by scope_note(domain): the per-domain SCOPE note (BUSINESS: answer only about the user's own financial data, no app source/architecture; APP: answer only about the application, no personal financial data) plus a shared rule that states today's date and instructs the model to reply exactly `OUT_OF_SCOPE` (the SENTINEL token) when a question is outside its scope or unanswerable from what it was given.
3. If the domain is not one of the two strict ones, it skips the scope note entirely and only appends today's date (the first half of _RULES), so a non-strict domain still gets the date without the strict refusal instruction.

The limitation is reinforced downstream by guard_answer (lines 89–101): the OUT_OF_SCOPE sentinel and invented future-dated rows are replaced with a short refusal (no_info), and in the App domain any figure not present in the question or the documentation grounds the answer as invented and replaces it with the refusal. So apply_scope does the prompt-side enforcement (removing out-of-domain input and injecting the scope rule) while guard_answer does the output-side enforcement.

## Work done

## Files changed (exact state)
- none

## Verification
Not applicable: no files were changed.

## Not run / open issues
- Browser E2E, real model quality and anything not listed above as PASSED were not verified by this run.

Tokens (as reported by the provider): in 6427, out 522
