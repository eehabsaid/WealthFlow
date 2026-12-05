# Task 20261113-063010-explain-how-select-tts-profile
Goal: Explain how select_tts_profile in ai/services/speech/tts.py chooses a voice profile for a given text.
Status: ANSWERED

## Answer (no file changes were made)
select_tts_profile(text) in ai/services/speech/tts.py picks between two global, settings-based TTS profiles (stored as AISetting rows via get_speech_config in ai/services/speech/settings.py): "tts" (general) and "tts_ar" (optional Arabic). It first fetches the "tts_ar" profile with its secret. If the text is detected as Arabic by is_arabic_text — a structural check that counts letters and requires at least half of all alphabetic characters to fall in Arabic Unicode ranges (0x0600-0x06FF, 0x0750-0x077F, 0x08A0-0x08FF, 0xFB50-0xFDFF, 0xFE70-0xFEFF) — AND the Arabic profile is usable (enabled and has both endpoint and model set, i.e. _usable), it returns that profile, forcing language to "ar" when the configured language is empty or "auto". Otherwise it falls back to the general "tts" profile if that one is usable. If neither profile is enabled+configured for the text, it raises RuntimeError("Text-to-speech is disabled or not configured for this text"). In either selected-profile case the result passes through _with_uploaded_voice: if the profile's model name contains "chatterbox" and it has no voice of its own, the voice sample uploaded in Settings (voice_sample_path) is attached as the voice. No file changes were needed; I only read tts.py and settings.py.

## Work done

## Files changed (exact state)
- none

## Verification
Not applicable: no files were changed.

## Not run / open issues
- Browser E2E, real model quality and anything not listed above as PASSED were not verified by this run.

Tokens (as reported by the provider): in 11841, out 451
