# Task 20261113-063230-explain-how-catalog-in-ai-serv
Goal: Explain how catalog in ai/services/investigation/scope.py builds the list of models the investigation can read.
Status: ANSWERED

## Answer (no file changes were made)
catalog() in ai/services/investigation/scope.py builds the readable-model list in four steps: (1) Candidate pool — it calls host_apps() from ai/conf (the AI_HOST_APPS Django setting, defaulting to an empty list) and collects every concrete model of those app configs via apps.get_app_config(label).get_models() into the set `core`. (2) Denials — a model is skipped if its class name is in DENIED_MODELS (AISetting, AppSettings, AuthToken, Document, LegalVersion, PlanPrice, etc.), starts with a DENIED_PREFIXES entry ("AI", covering chat history, prompts, knowledge, model versions), or is abstract. (3) Scoping — for each remaining model it decides how rows are isolated: if the model has a concrete FK field literally named `owner` (_direct()), it is registered as ModelInfo(model, "owner"); otherwise if its name is in GLOBAL_MODELS (ExchangeRate, ExchangeRateHistory, GoldPrice, GoldPriceHistory, Plan — market/plan data with no personal data) it is registered with scope None (readable as-is); otherwise _scope_path() does a BFS (up to MAX_DEPTH=3 hops) over the model's FK/OneToOne links looking for the shortest chain to any model that itself has an `owner` FK, preferring hop names in PREFERRED_HOPS (owner, asset, company, scenario, ...), and returns a lookup path like "company__owner"; if no chain is found the model is excluded entirely. (4) Result — the accepted models are returned as a dict {ModelName: ModelInfo(model, scope)} keyed by class name, memoized with @lru_cache(maxsize=1). Downstream, scoped_queryset() enforces the scope: scope None → manager.all(), otherwise manager.filter(**{scope: user}), so every read is limited to the current user's rows.

## Work done

## Files changed (exact state)
- none

## Verification
Not applicable: no files were changed.

## Not run / open issues
- Browser E2E, real model quality and anything not listed above as PASSED were not verified by this run.

Tokens (as reported by the provider): in 10847, out 478
