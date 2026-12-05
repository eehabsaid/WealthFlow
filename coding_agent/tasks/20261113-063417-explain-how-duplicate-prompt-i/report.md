# Task 20261113-063417-explain-how-duplicate-prompt-i
Goal: Explain how duplicate_prompt in ai/services/prompt_service/mutation_mixin.py copies a prompt.
Status: ANSWERED

## Answer (no file changes were made)
duplicate_prompt (ai/services/prompt_service/mutation_mixin.py:104-129) works as follows: 1) It looks up the source with AIPrompt.objects.filter(id=prompt_id, is_active=True).first() and returns (False, "Source prompt not found.", None) if absent — so it only duplicates active prompts. 2) It builds a unique copy name: starts with f"{source.name} (Copy)" and, while a case-insensitive match (name__iexact) exists among active prompts, increments a counter producing "<name> (Copy) 2", "<name> (Copy) 3", etc. (note: uniqueness is not enforced by a DB constraint, just checked at copy time). 3) It creates a new AIPrompt row copying user, content, category, description, and is_favorite from the source, with is_active=True and display_order = source.display_order + 1. Usage counters are not copied (they default to fresh values). 4) It returns (True, None, serialize_prompt(new_prompt)) — the serialized new prompt. All mutations are plain ORM create/save with no transaction wrapper or permission check beyond the is_active filter.

## Work done

## Files changed (exact state)
- none

## Verification
Not applicable: no files were changed.

## Not run / open issues
- Browser E2E, real model quality and anything not listed above as PASSED were not verified by this run.

Tokens (as reported by the provider): in 6168, out 340
