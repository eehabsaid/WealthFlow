"""Direction-safe wording for user-entered names that sit next to numbers (AI text and readable exports)."""

from __future__ import annotations

import re

FSI, PDI = "\u2068", "\u2069"
ISOLATES = re.compile("[\u2066-\u2069]")
_RTL = re.compile("[\u0590-\u08ff\ufb1d-\ufdff\ufe70-\ufeff]")


def isolate(text) -> str:
    """Wrap right-to-left text in a first-strong isolate so neighbouring numbers and signs never reorder."""
    value = "" if text is None else str(text)
    return f"{FSI}{value}{PDI}" if _RTL.search(value) else value


def strip_isolates(text: str) -> str:
    """Remove the isolate marks again for outputs whose fonts cannot draw them (they do their own bidi)."""
    return ISOLATES.sub("", text)
