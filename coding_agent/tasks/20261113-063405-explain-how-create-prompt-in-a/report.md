# Task 20261113-063405-explain-how-create-prompt-in-a
Goal: Explain how create_prompt in ai/services/prompt_service/mutation_mixin.py validates and saves a prompt.
Status: ANSWERED

## Answer (no file changes were made)
create_prompt (ai/services/prompt_service/mutation_mixin.py, lines 13-37) works in two phases. 1) Validation: it calls AIPromptService.validate_prompt_data(data) (defined in PromptValidationMixin, ai/services/prompt_service/validation_mixin.py). That validator strips and checks the name (required, max 255 chars, and unique case-insensitively among active prompts), checks the content (required, max 10000 chars), and resolves a category: by category_id, else by category_code, falling back to the active 'general' category, else any active category, else a 'Valid prompt category is required' error. It returns (is_valid, errors, category); if invalid, create_prompt returns (False, errors, None) and creates nothing. 2) Save: on success it re-reads/normalizes the fields (name, content, description stripped; is_favorite as bool; display_order as int default 0) and calls AIPrompt.objects.create(...) with user set only if the passed user is authenticated, is_active=True, and the resolved category. It then returns (True, None, serialize_prompt(prompt)) using ai.services.prompt_serializer.serialize_prompt. Note: there is no ownership check beyond optional user assignment, and validation is not enforced at the model level.

## Work done

## Files changed (exact state)
- none

## Verification
Not applicable: no files were changed.

## Not run / open issues
- Browser E2E, real model quality and anything not listed above as PASSED were not verified by this run.

Tokens (as reported by the provider): in 14905, out 428
