# Task 20261113-063439-explain-how-agent-enabled-in-a
Goal: Explain how agent_enabled in ai/services/agent/settings.py decides whether the agent is on.
Status: COMPLETED

## Work done
- P1 Read settings.py: done - Read ai/services/agent/settings.py. agent_enabled() (lines 28-29) reads the global AISetting 'ai_agent_enabled' (user=None) via _global() with default 'true', strips and lowercases it, and returns True unless the value is in _FALSE ('false','0','no','off') — so the agent is on by default and only off when explicitly set to one of those strings. It is a global sysadmin switch, independent of the pe

## Files changed (exact state)
- none

## Verification
Overall: NOT VERIFIED (nothing ran)
Checks: 0 passed, 0 failed, 1 skipped, 0 not run
Automated tests: no automated test step was configured for these files
Browser E2E: NOT PERFORMED (no UI files changed, so it was not required)
- checks: SKIPPED - no files were written

## Not run / open issues
- Browser E2E, real model quality and anything not listed above as PASSED were not verified by this run.

Tokens (as reported by the provider): in 9375, out 385

## Agent's own summary (unverified claims)
- Read ai/services/agent/settings.py. agent_enabled() (lines 28-29) reads the global AISetting 'ai_agent_enabled' (user=None) via _global() with default 'true', strips and lowercases it, and returns True unless the value is in _FALSE ('false','0','no','off') — so the agent is on by default and only off when explicitly set to one of those strings. It is a global sysadmin switch, independent of the per-user ai_chat_mode; agent_active() (line 121) combines agent_enabled() with the user's chat mode be
