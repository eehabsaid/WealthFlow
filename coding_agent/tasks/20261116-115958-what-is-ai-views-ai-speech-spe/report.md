# Task 20261116-115958-what-is-ai-views-ai-speech-spe
Goal: What is `ai/views/ai_speech/speech_views.py` for? List its main functions or classes with one line each. Answer only; do not plan or change anything.
Status: ANSWERED

## Answer (no file changes were made)
ai/views/ai_speech/speech_views.py defines authenticated REST endpoints for AI speech (STT/TTS), with all provider credentials kept server-side. Main contents:

- AIWorkspaceSpeechMixin(PermissionRequiredMixin): base mixin requiring the "wealthflow_ai" permission for every speech view.
- SpeechCapabilitiesView: GET endpoint returning whether STT (speech_runtime_enabled + config enabled/configured) and TTS (tts_available) are active.
- SpeechTranscribeView: POST endpoint accepting an "audio" file (max 25 MB), calling transcribe_audio() and returning the transcribed text (404 if local speech disabled, 502 on failure).
- SpeechSynthesizeView: POST endpoint taking {"text"} (capped at 100,000 chars), returning synthesized audio via synthesize_speech() (204 if nothing speakable, 502 on failure).

It also defines MAX_SPEECH_INPUT_CHARS (100000) as a sanity cap on the TTS request body.

## Work done

## Files changed (exact state)
- none

## Verification
Not applicable: no files were changed.

## Not run / open issues
- Browser E2E, real model quality and anything not listed above as PASSED were not verified by this run.

Tokens (as reported by the provider): in 10389, out 313
