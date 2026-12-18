"""Colours of generated files (Word, PDF, Excel, HTML), taken from the theme the user is in.

`export_color(name)` returns "RRGGBB". When the host project gives no theme values,
the built-in palette below (the original dark-blue brand) is used.
"""

from __future__ import annotations

import re

from ai.host import theme_values

_DEFAULTS = {
    "brand": "0D1530",
    "on-brand": "FFFFFF",
    "accent": "1A6EF5",
    "border": "C9D6F0",
    "zebra": "F3F6FD",
    "muted": "4A6399",
}
_HEX = re.compile(r"^#([0-9a-fA-F]{6})$")


def export_color(name: str) -> str:
    value = theme_values().get(f"export-{name}", "")
    match = _HEX.match(value)
    return match.group(1).upper() if match else _DEFAULTS[name]


def theme_css_value(name: str, fallback: str, theme_id: str | None = None) -> str:
    """Raw value of a theme token (any CSS colour), e.g. `bg-primary`, for HTML output."""
    return theme_values(theme_id).get(name) or fallback


def theme_hex(name: str, fallback: str, theme_id: str | None = None) -> str:
    """A theme token as "RRGGBB" (for Word), or the fallback when it is not a plain hex colour."""
    value = theme_values(theme_id).get(name, "")
    match = re.match(r"^#([0-9a-fA-F]{6}|[0-9a-fA-F]{3})$", value)
    if not match:
        return fallback
    digits = match.group(1)
    return ("".join(c * 2 for c in digits) if len(digits) == 3 else digits).upper()
