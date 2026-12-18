"""Colours of the theme a file is generated in (Word, PDF, Excel, HTML).

Values are read from the theme's own CSS file, so a new theme file styles every
generated document too. Theme choice, in order: the `theme_id` passed in, the
theme of the signed-in user of the current request, the default theme.
"""

import re
from contextvars import ContextVar

from .registry import theme_css_text, user_theme

_request_user = ContextVar("wf_export_user", default=None)
_HEX = re.compile(r"^#([0-9a-fA-F]{6}|[0-9a-fA-F]{3})$")
_VAR = re.compile(r"^var\(\s*(--[\w-]+)\s*\)$")


def set_request_user(user):
    return _request_user.set(user)


def reset_request_user(token):
    _request_user.reset(token)


def current_theme_id(theme_id=None):
    if theme_id:
        return str(theme_id).lower()
    theme = user_theme(_request_user.get())
    return theme["id"] if theme else None


def _declarations(theme_id):
    return dict(re.findall(r"^\s*(--[\w-]+)\s*:\s*([^;]+);", theme_css_text(theme_id), re.M))


def _hex6(value):
    match = _HEX.match(value.strip())
    if not match:
        return None
    digits = match.group(1)
    digits = "".join(c * 2 for c in digits) if len(digits) == 3 else digits
    return digits.upper()


def theme_values(theme_id=None):
    """`{token_name_without_dashes: value}` of the theme, with every `var(--x)` reference resolved."""
    declared = _declarations(current_theme_id(theme_id) or "")

    def resolve(value, depth=0):
        ref = _VAR.match(value.strip())
        if ref and depth < 6 and ref.group(1) in declared:
            return resolve(declared[ref.group(1)], depth + 1)
        return value.strip()

    return {name[2:]: resolve(value) for name, value in declared.items()}


def export_palette(theme_id=None):
    """`{token_name_without_dashes: "RRGGBB"}` for every token whose value is a plain hex colour."""
    return {name: color for name, value in theme_values(theme_id).items() if (color := _hex6(value))}


def export_colors(theme_id=None):
    """Only the `--export-*` tokens, keyed without the prefix: `brand`, `accent`, `cat-1`, ..."""
    return {k[len("export-"):]: v for k, v in export_palette(theme_id).items() if k.startswith("export-")}
