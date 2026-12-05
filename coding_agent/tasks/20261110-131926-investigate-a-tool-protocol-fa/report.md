# Task 20261110-131926-investigate-a-tool-protocol-fa
Goal: Investigate a tool-protocol failure in the WealthFlow local coding agent.

**Observed failure:**
During a task to create root-level BACKLOG.md, Agent2 repeatedly generated invalid protocol JSON for the `edit_files` tool. The runtime retried the model response three times and then stopped the task.

**Investigate these areas:**
1. How Agent2 is instructed to generate tool calls.
2. The code that parses and validates model tool-call responses.
3. The retry and repair mechanism for malformed responses.
4. The `edit_files` tool schema and argument validation.
5. Whether prompt formatting, response truncation, JSON extraction, or protocol/schema mismatch caused this failure.

**Requirements:**
- Read-only investigation. Do not modify files.
- Trace the actual execution path from model response to tool execution.
- Identify the exact failure point and root cause, supported by code references or logs.
- Determine whether this affects only `edit_files` or other tools too.
- Recommend the smallest reliable fix.
- Do not change the model, fine-tune it, or redesign the agent architecture.

**Return:** Root cause, evidence, affected components, and a concrete minimal fix proposal.
Status: ANSWERED

## Answer (no file changes were made)
## Root Cause

The local model (Ollama) generates a complete but **invalid JSON** response for `edit_files` with a ~9KB markdown `content` string. The JSON is NOT truncated (`finish_reason: "stop"`, the closing `"}}]}}` is present in the tail), but contains at least one character in the middle 6607 chars (not stored in the ledger) that breaks `json.JSONDecoder().raw_decode()` — most likely an **unescaped literal newline (0x0A), a smart quote (U+201C/U+201D), or an unescaped control character** inside the markdown content string. Local models are unreliable at maintaining JSON string escaping over long payloads.

## Evidence

1. **Ledger** (`coding_agent/tasks/20261110-130741-.../ledger.json` lines 110-140):
   - 3 consecutive `invalid_reply` events, all with `finish_reason: "stop"` (not truncated)
   - `chars: 9607` and `7277` (full responses, not cut off)
   - `note: "no usable JSON object; the reply began: ..."` — the parser's `_scan` exhausted all `{` positions
   - Stop reason: `"the model gave 3 replies in a row that were not valid protocol JSON"`

2. **Parser** (`ai/dev_agent/engine/protocol.py` lines 82-93): `_scan()` calls `raw_decode` at each `{` position; on `ValueError` it advances to the next `{`. Since all subsequent `{` chars are inside the broken string, every attempt fails and `_scan` returns `None` → `parse_reply` returns `Action("invalid", ...)`.

3. **Retry mechanism** (`ai/dev_agent/engine/session.py` lines 77-86): On invalid, appends a NUDGE message and continues. After 3 consecutive invalids, returns `PhaseResult("stopped", ...)`. The NUDGE says "Reply with EXACTLY ONE JSON object" but the model regenerates the same malformed large content each time.

4. **Ollama adapter** (`ai/dev_agent/providers/adapters.py` line 49-50): Maps `done_reason` to `finish_reason`. Ollama reports `"stop"` when the model finishes naturally — it does NOT report `"length"` for a complete (but malformed) response. So the truncation guard in session.py (line 69) never fires.

## Why it's specific to `edit_files` with large content

- `edit_files` requires the entire file content as a JSON string value. A 24-item BACKLOG.md is ~9KB of markdown with em-dashes, arrows, backticks, bold markers.
- Read-only tools (`read_file`, `grep`, `search_index`) have tiny argument payloads — local models handle those correctly.
- The issue is the **length and complexity of the string content**, not the tool schema itself.

## Affected components

| File | Role |
|------|------|
| `ai/dev_agent/engine/protocol.py` `_scan()` | Fails to parse the malformed JSON; no repair attempt |
| `ai/dev_agent/engine/session.py` lines 77-86 | Retry/NUDGE loop; gives up after 3 |
| `ai/dev_agent/tools/edit.py` `edit_files()` | The tool that requires large content strings (victim, not cause) |
| `ai/dev_agent/providers/adapters.py` Ollama | Reports `"stop"` for complete responses (correct behavior) |

All tools are potentially affected if their args contain long string values, but in practice only `edit_files` (and `note_proposal` with large text) generate payloads large enough to trigger the issue.

## Minimal fix proposal

**File:** `ai/dev_agent/engine/protocol.py`, function `_scan()`

Add a JSON-repair pass when `raw_decode` fails on the first `{` that looks like a tool call. The repair handles the 3 most common local-model malformations:

```python
import re

def _repair_json(text: str) -> str:
    """Fix the most common local-model JSON malformations (non-destructive: only applies to the candidate object)."""
    # 1. Smart/curly quotes → straight quotes
    text = text.replace('\u201c', '"').replace('\u201d', '"')
    # 2. Literal control chars inside strings (newlines, tabs) → escaped sequences
    #    Only safe to do globally when the text is a single JSON object candidate.
    text = re.sub(r'(?<!\\)\n', '\\n', text)
    text = re.sub(r'(?<!\\)\t', '\\t', text)
    # 3. Trailing commas before } or ]
    text = re.sub(r',\s*([}\]])', r'\1', text)
    return text
```

Then in `_scan`, when `raw_decode` raises `ValueError` at the first `{` position, try `_repair_json` on the substring from that `{` to the matching end (or to the end of text) and retry `raw_decode`:

```python
def _scan(text: str) -> Action | None:
    decoder, pos = json.JSONDecoder(), 0
    first_attempt = True
    while (start := text.find("{", pos)) >= 0:
        pos = start + 1
        try:
            obj, _ = decoder.raw_decode(text, start)
        except ValueError:
            if first_attempt:
                first_attempt = False
                candidate = text[start:]  # from first { to end
                repaired = _repair_json(candidate)
                try:
                    obj, _ = decoder.raw_decode(repaired, 0)
                except ValueError:
                    continue
            else:
                continue
        found = _read(obj) if isinstance(obj, dict) else None
        if found:
            return found
    return None
```

**Why this is safe and minimal:**
- Only activates when the normal parse already failed (zero impact on valid responses).
- Only applies to the first `{` candidate (the tool-call object), not to nested content.
- The 3 repairs are conservative: smart-quote replacement is unambiguous, control-char escaping only affects characters that are invalid in JSON strings anyway, trailing-comma removal is a well-known model drift.
- No architecture change, no model change, no schema change.
- A regression test can be added in `ai/dev_agent/tests/test_protocol_drift.py` with a parametrized case that includes a literal newline inside a JSON string.

**What was NOT verified:** The exact byte in the middle 6607 chars that breaks the JSON (the ledger only stores first/last 1500 chars). The diagnosis is by elimination: the response is complete, the structure is correct at both ends, and the only variable is the content string's internal characters.

## Work done

## Files changed (exact state)
- none

## Verification
Not applicable: no files were changed.

## Not run / open issues
- Browser E2E, real model quality and anything not listed above as PASSED were not verified by this run.

Tokens (as reported by the provider): in 241501, out 14088
