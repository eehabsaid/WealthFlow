# Task 20261116-130509-how-does-the-class-azureopenai
Goal: How does the class `AzureOpenAIProvider` in `ai/integrations/azure_openai_provider/__init__.py` work? List its methods and say what each one is for. Answer only; do not plan or change anything.
Status: ANSWERED

## Answer (no file changes were made)
## `AzureOpenAIProvider` — how it works

**Class:** `ai/integrations/azure_openai_provider/__init__.py` (lines 33–167)

**Inheritance:** `AzureOpenAIConfigMixin` (from `config.py`) + `BaseAIProvider`

**Key attributes:**
- `PROVIDER_NAME = "azure"`
- `supports_tools = True`

All HTTP calls go through `make_json_http_request` (stdlib `urllib`-based), so no `requests` dependency. Secrets (the API key) are always passed into a `secrets` list and redacted from any error text via `redact_secrets`.

---

### Methods

| Method | Purpose |
|---|---|
| **`__init__(api_key, endpoint, deployment, api_version, timeout)`** | Stores and normalises the four Azure connection parameters. Strips whitespace, rstrips trailing `/` from the endpoint, defaults `api_version` to `"2024-06-01"`, and clamps `timeout` to at least 1 second. |
| **`generate(messages, tools=None, **kwargs)`** | The main chat-completion call. Validates that `api_key`, `endpoint`, and `deployment` are set (returns an error dict if not). Builds the URL `…/openai/deployments/<deployment>/chat/completions?api-version=…`, sends a POST with `api-key` header and a JSON body of `messages` (+ optional `tools`). Returns a dict with `content`, `tool_calls`, `prompt_tokens`, `completion_tokens`, and `error`. On HTTP failure or malformed response, returns an empty-content dict with a redacted `error` string. |
| **`check_connection()`** | Lightweight connectivity test. GETs `…/openai/deployments?api-version=…` and returns `{reachable, version, error, response_time_ms}`. No deployment name is required — it only checks that the API key and endpoint respond. |
| **`list_models()`** | GETs the same deployments list endpoint and extracts each item's `id` into a list of `{"name": id, "model": id}`. If the request fails or returns no data, falls back to returning the single configured `deployment` (if set) or an empty list. |
| **`check_model_available(model)`** | Quick availability check. Compares the requested `model` (or falls back to `self.deployment`) against a non-empty string, then simply verifies that `api_key` and `endpoint` are both set. Returns `True`/`False`. It does **not** make a network call — it's a config-presence check. |

---

### Summary of design
- **Deployment-based, not model-based:** Azure OpenAI requires a *deployment* name; the class treats it as the primary identifier.
- **No external HTTP library:** uses the shared `make_json_http_request` helper.
- **Secret safety:** the API key is never logged or returned; `redact_secrets` scrubs it from any error string before it reaches the caller.
- **Graceful degradation:** every method handles the "not configured" case by returning an empty/error structure rather than raising.
- **Package split (200-line rule):** config/schema logic lives in `config.py` (`AzureOpenAIConfigMixin`); the provider class stays in `__init__.py` because tests patch `make_json_http_request` in this module's namespace.

## Work done

## Files changed (exact state)
- none

## Verification
Not applicable: no files were changed.

## Not run / open issues
- Browser E2E, real model quality and anything not listed above as PASSED were not verified by this run.

Tokens (as reported by the provider): in 7162, out 859
