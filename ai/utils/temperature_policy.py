"""One place that decides the model temperature for every AI call.

Pure Python (no Django, no host imports), so it travels with the ai/ folder. Call sites ask `temperature_for("<purpose>")`;
a call that names no purpose gets the "default" purpose, which follows the temperature saved in Settings > AI Advisor.
To change a value, edit TEMPERATURES here; nothing else needs configuring."""

from __future__ import annotations

TEMPERATURES = {
    "extraction": 0.0,   # yes/no, intent, slot filling, one-word answers
    "memory": 0.0,       # background notes the model writes about the user
    "tool_call": 0.1,    # agent steps that choose and call tools
    "code": 0.1,         # code and the coding agent
    "translate": 0.1,
    "analysis": 0.2,     # numbers and answers built from data
    "writing": 0.4,      # documents and long-form text
    "brainstorm": 0.7,   # ideas and options
}
DEFAULT_PURPOSE = "default"
FALLBACK = 0.2          # the "default" purpose when no setting is saved, and any unknown purpose
CAP = 0.3               # extraction, memory, tool_call and code never go above this, whatever the setting says
CAPPED = frozenset({"extraction", "memory", "tool_call", "code"})
FOLLOWS_SETTING = frozenset({DEFAULT_PURPOSE, "writing", "brainstorm"})   # only these follow the user's saved temperature
MAX_SETTING = 2.0
LADDERS = {   # temperatures tried in turn when a translation is rejected: stricter first, looser only on retry
    "translate": (0.1, 0.3),
    "translate_line": (0.1, 0.4, 0.7),
}


def _as_setting(value) -> float | None:
    """The saved setting as a float inside 0..MAX_SETTING, or None when it is blank or invalid."""
    try:
        number = float(value)
    except (TypeError, ValueError):
        return None
    return number if 0.0 <= number <= MAX_SETTING else None


def temperature_for(purpose: str | None = None, user_setting=None) -> float:
    """The temperature for `purpose`. `user_setting` is the value saved in Settings (a number or numeric text, or None)."""
    key = purpose or DEFAULT_PURPOSE
    value = TEMPERATURES.get(key, FALLBACK)
    if key in FOLLOWS_SETTING:
        saved = _as_setting(user_setting)
        if saved is not None:
            value = saved
    if key in CAPPED:
        value = min(value, CAP)
    return float(value)


def temperature_ladder(name: str) -> tuple[float, ...]:
    """The retry temperatures for `name` (see LADDERS)."""
    return LADDERS[name]
