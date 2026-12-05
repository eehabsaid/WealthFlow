# Task 20261113-063054-explain-how-build-tts-payload-
Goal: Explain how build_tts_payload in ai/services/speech/tts.py builds the request sent to the speech engine.
Status: ANSWERED

## Answer (no file changes were made)
build_tts_payload(cfg, text) in ai/services/speech/tts.py (lines 55-63) assembles an OpenAI-compatible TTS request body as a plain dict. It always includes two keys: "model" (taken from cfg["model"], the endpoint's model name) and "input" (the text chunk to speak). Three optional keys are added only when set in the selected profile config (cfg): "voice" if cfg has a voice (which may be a voice id, or a path to an uploaded voice sample injected by _with_uploaded_voice for Chatterbox profiles), "response_format" from cfg["format"], and "language" from cfg["language"] — but only when language is non-empty and not "auto" (auto is omitted so the endpoint decides). The returned dict is then serialized with json.dumps and POSTed to cfg["endpoint"] in _synthesize_chunk, with auth headers from client._auth_headers(cfg). The profile itself is chosen by select_tts_profile: the tts_ar profile when the text is mostly Arabic script (is_arabic_text), otherwise the general tts profile, each via get_speech_config with include_secret=True.

## Work done

## Files changed (exact state)
- none

## Verification
Not applicable: no files were changed.

## Not run / open issues
- Browser E2E, real model quality and anything not listed above as PASSED were not verified by this run.

Tokens (as reported by the provider): in 6280, out 348
