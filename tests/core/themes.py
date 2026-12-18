"""The themes the app offers: one folder of CSS files per theme in static/css/themes/."""

import re
from pathlib import Path

THEMES_DIR = Path(__file__).resolve().parents[2] / "static" / "css" / "themes"


def _meta(theme_id, key):
    text = "".join(part.read_text(encoding="utf-8") for part in sorted((THEMES_DIR / theme_id).glob("*.css")))
    match = re.search(rf"--theme-{key}:\s*([^;]+);", text)
    return match.group(1).strip().strip("\"'") if match else ""


def theme_ids():
    ids = [path.name for path in THEMES_DIR.iterdir() if path.is_dir()]
    return sorted(ids, key=lambda theme_id: (int(_meta(theme_id, "order") or 1000), theme_id))


def theme_mode(theme_id):
    return _meta(theme_id, "mode") or "dark"
