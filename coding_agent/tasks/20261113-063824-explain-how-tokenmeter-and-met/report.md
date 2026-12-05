# Task 20261113-063824-explain-how-tokenmeter-and-met
Goal: Explain how TokenMeter and MeteredProvider in ai/services/usage/metering.py count tokens.
Status: ANSWERED

## Answer (no file changes were made)
TokenMeter is a plain counter object with two int fields, `prompt` and `completion`. Its `add(result)` method only runs when `result` is a dict; it reads `result['prompt_tokens']` and `result['completion_tokens']`, and for each value that is an int or float it increments the matching field by `int(val)`. Non-numeric or missing keys are ignored. MeteredProvider is a transparent proxy wrapping a real provider and a TokenMeter: `__getattr__` forwards every other attribute to the wrapped provider unchanged, but `generate()` and `generate_stream()` call the real provider first, then pass the returned result to `meter.add()`, then return it unmodified. For `generate_stream`, if the underlying provider has no callable `generate_stream`, it drops the `on_text` kwarg and falls back to `generate()`. Net effect: every LLM call's reported prompt/completion token counts are accumulated on the shared meter without altering the provider's behavior.

## Work done

## Files changed (exact state)
- none

## Verification
Not applicable: no files were changed.

## Not run / open issues
- Browser E2E, real model quality and anything not listed above as PASSED were not verified by this run.

Tokens (as reported by the provider): in 5185, out 278
