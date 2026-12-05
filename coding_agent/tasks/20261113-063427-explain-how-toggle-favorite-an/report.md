# Task 20261113-063427-explain-how-toggle-favorite-an
Goal: Explain how toggle_favorite and record_usage in ai/services/prompt_service/mutation_mixin.py update a prompt.
Status: ANSWERED

## Answer (no file changes were made)
Both methods live on PromptMutationMixin (ai/services/prompt_service/mutation_mixin.py) and follow the same pattern: look up the prompt with AIPrompt.objects.filter(id=prompt_id, is_active=True).first(); if not found return (False, "Prompt not found.", None); otherwise mutate the in-memory instance and save it.

toggle_favorite (lines 84–91): loads the active prompt, flips prompt.is_favorite = not prompt.is_favorite, calls prompt.save() (a full save — all fields, which also refreshes the auto_now updated_at field), and returns (True, None, serialize_prompt(prompt)) so the caller gets the fresh serialized prompt.

record_usage (lines 94–102): loads the active prompt the same way, increments prompt.usage_count += 1, sets prompt.last_used_at = timezone.now(), and calls prompt.save(update_fields=["usage_count", "last_used_at", "updated_at"]) — a targeted update touching only those three columns (updated_at is included because it is auto_now and would otherwise be stale in the saved instance). It likewise returns (True, None, serialize_prompt(prompt)).

Related model context (ai/models/ai_prompt.py): usage_count is an IntegerField defaulting to 0, last_used_at is a nullable DateTimeField, and updated_at is auto_now=True — which is why record_usage explicitly lists updated_at in update_fields. Note there is no explicit transaction/atomic wrapper around either method; the updates are single-row saves.

## Work done

## Files changed (exact state)
- none

## Verification
Not applicable: no files were changed.

## Not run / open issues
- Browser E2E, real model quality and anything not listed above as PASSED were not verified by this run.

Tokens (as reported by the provider): in 10883, out 432
