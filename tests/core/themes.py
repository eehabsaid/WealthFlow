"""The themes the app offers: one CSS file per theme in static/css/themes/."""

import re
from pathlib import Path

THEMES_DIR = Path(__file__).resolve().parents[2] / "static" / "css" / "themes"


def _meta(theme_id, key):
    text = (THEMES_DIR / f"{theme_id}.css").read_text(encoding="utf-8")
    match = re.search(rf"--theme-{key}:\s*([^;]+);", text)
    return match.group(1).strip().strip("\"'") if match else ""


def theme_ids():
    ids = [path.stem for path in THEMES_DIR.glob("*.css")]
    return sorted(ids, key=lambda theme_id: (int(_meta(theme_id, "order") or 1000), theme_id))


def theme_mode(theme_id):
    return _meta(theme_id, "mode") or "dark"
