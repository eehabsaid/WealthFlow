import html
import re


def _sec(number, title, level, purpose, steps=None, notes=None, sysadmin_only=False):
    return {
        "number": number,
        "title": title,
        "level": level,
        "purpose": purpose,
        "steps": steps or [],
        "notes": notes or [],
        "sysadmin_only": sysadmin_only,
    }


def kebab_id(number: str, title: str) -> str:
    """Generate a unique kebab-case id from number + title."""
    slug = re.sub(r"[^a-z0-9\u0600-\u06FF]+", "-", title.lower()).strip("-")
    return f"sec-{number.replace('.', '-')}-{slug}"


def esc(text: str) -> str:
    return html.escape(text, quote=True)
