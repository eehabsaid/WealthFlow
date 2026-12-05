# Task 20261116-125409-what-is-ai-views-ai-prompt-vie
Goal: What is `ai/views/ai_prompt_views.py` for? List its main functions or classes with one line each. Answer only; do not plan or change anything.
Status: ANSWERED

## Answer (no file changes were made)
ai/views/ai_prompt_views.py provides the REST API for managing AI prompts (a prompt library). It is a thin Django view layer that delegates all business logic to AIPromptService (ai.services). Its contents:
- _api_auth_required(request): returns a 401 JsonResponse if the user is not authenticated.
- AIPromptListView: GET lists/searches/prompts paginated (filters by category, search, favorites, sort) and POST creates a new prompt.
- AIPromptDetailView: GET retrieves one prompt by pk, PUT updates it, DELETE removes it.
- AIPromptFavoriteView: POST toggles the favorite flag on a prompt.
- AIPromptUseView: POST records a usage event for a prompt.
- AIPromptDuplicateView: POST duplicates an existing prompt (returns 201 with the copy).
- AIPromptCategoryListView: GET returns the list of prompt categories.

## Work done

## Files changed (exact state)
- none

## Verification
Not applicable: no files were changed.

## Not run / open issues
- Browser E2E, real model quality and anything not listed above as PASSED were not verified by this run.

Tokens (as reported by the provider): in 6425, out 244
