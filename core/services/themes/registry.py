"""Theme registry: every file in static/css/themes/ is one theme.

The file name (without .css) is the theme id. Meta values are read from the
file itself: --theme-mode (dark|light), --theme-icon and --theme-order.
"""

import hashlib
import re
from pathlib import Path

from django.contrib.staticfiles import finders
from django.templatetags.static import static

THEMES_DIR = "css/themes"
DEFAULT_THEME_ID = "dark"
_MODES = ("dark", "light")
_ID_RE = re.compile(r"^[a-z0-9][a-z0-9_-]*$")
_META_RE = re.compile(r"--(theme-mode|theme-icon|theme-order|bg-primary)\s*:\s*([^;]+);")
_cache = {"stamp": None, "themes": []}


def _theme_files():
    files = {}
    for root in finders.find(THEMES_DIR, all=True) or []:
        for path in Path(root).glob("*.css"):
            if _ID_RE.match(path.stem):
                files.setdefault(path.stem, path)
    return files


def _read_theme(theme_id, path):
    text = path.read_text(encoding="utf-8")
    meta = {key: value.strip().strip("\"'") for key, value in _META_RE.findall(text)}
    mode = meta.get("theme-mode", "dark")
    order = meta.get("theme-order", "")
    return {
        "id": theme_id,
        "mode": mode if mode in _MODES else "dark",
        "icon": meta.get("theme-icon", ""),
        "theme_color": meta.get("bg-primary", ""),
        "order": int(order) if order.isdigit() else 1000,
        "url": static(f"{THEMES_DIR}/{path.name}"),
        "version": hashlib.sha256(text.encode("utf-8")).hexdigest()[:10],
    }


def get_theme_registry():
    files = _theme_files()
    stamp = tuple(sorted((key, path.stat().st_mtime_ns) for key, path in files.items()))
    if _cache["stamp"] != stamp:
        themes = [_read_theme(key, path) for key, path in files.items()]
        themes.sort(key=lambda item: (item["order"], item["id"]))
        _cache.update(stamp=stamp, themes=themes)
    return _cache["themes"]


def default_theme(themes=None):
    themes = themes if themes is not None else get_theme_registry()
    for theme in themes:
        if theme["id"] == DEFAULT_THEME_ID:
            return theme
    return themes[0]


def theme_mode(theme_id):
    for theme in get_theme_registry():
        if theme["id"] == str(theme_id).lower():
            return theme["mode"]
    return default_theme()["mode"]


def theme_css_text(theme_id):
    """Source text of a theme file, falling back to the default theme for an unknown id."""
    files = _theme_files()
    path = files.get(theme_id) or files[default_theme()["id"]]
    return path.read_text(encoding="utf-8")


def is_known_theme(theme_id):
    return any(theme["id"] == theme_id for theme in get_theme_registry())


def user_theme(user, themes=None):
    """The theme a signed-in user chose (their profile), else the default theme.

    Anonymous visitors get None: their pages use the last theme used on this device.
    """
    if user is None or not user.is_authenticated:
        return None
    from core.models import UserProfile

    chosen = UserProfile.objects.filter(user=user).values_list("preferred_theme", flat=True).first()
    themes = themes if themes is not None else get_theme_registry()
    return next((theme for theme in themes if theme["id"] == chosen), default_theme(themes))


def theme_context(request=None):
    themes = get_theme_registry()
    default = default_theme(themes)
    own = user_theme(getattr(request, "user", None), themes)
    items = [{**theme, "default": theme["id"] == default["id"]} for theme in themes]
    return {
        "themes": themes,
        "default_theme": default,
        "active_theme": own or default,
        "themes_json": {"themes": items, "active": own["id"] if own else ""},
    }
