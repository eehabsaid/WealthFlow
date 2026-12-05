# Task 20261112-104605-explain-how-ai-dev-agent-guard
Goal: Explain how ai/dev_agent/guard/commands.py classifies a command that isn't on any explicit allow or deny list.
Status: ANSWERED

## Answer (no file changes were made)
In `ai/dev_agent/guard/commands.py`, the `classify()` function (line 104) processes a command through a series of checks in order:

1. **Empty argv** → deny (line 106–107)
2. **Shell operators** (`&&`, `|`, `;`, `>`, etc.) → deny (line 108–109)
3. **Wrapper executables** (`bash`, `powershell`, `sudo`, `xargs`, …) → deny (line 111–112)
4. **`git`** → delegated to `_git()` which only allows the read-only subcommands in `GIT_READ` (line 113–114)
5. **`git-*` / `gitk` variants** → deny (line 115–116)
6. **Project deny-list prefix match** → deny (line 118–119)
7. **`ask_args` flag present** → ask (line 120–122)
8. **Path-escape check** (argument points outside the project root or is a URL) → ask (line 123–125)
9. **Project allow-list prefix match** → ALLOW (line 126–127)
10. **Project ask-list prefix match** → ask (line 128–129)
11. **Built-in DESTRUCTIVE set** (`rm`, `curl`, `ssh`, …) → ask (line 130–131)
12. **Built-in INSTALLERS set** (`pip`, `npm`, …) or `python -m pip`/`ensurepip` → ask (line 132–133)
13. **Fallback (line 134):** `return ask("not on the command whitelist")`

So a command that is **not** on any explicit allow or deny list, not a wrapper, not git, not in the DESTRUCTIVE or INSTALLERS sets, and not flagged by `ask_args` or a path-escape check, reaches the final line 134 and is classified as **ask** with the reason *"not on the command whitelist"*. In other words, the default posture is "require human approval" — a command is never silently allowed just because it wasn't explicitly blocked.

## Work done

## Files changed (exact state)
- none

## Verification
Not applicable: no files were changed.

## Not run / open issues
- Browser E2E, real model quality and anything not listed above as PASSED were not verified by this run.

Tokens (as reported by the provider): in 6968, out 823
