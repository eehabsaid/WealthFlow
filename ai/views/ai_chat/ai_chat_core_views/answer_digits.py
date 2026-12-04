"""Arabic-Indic digit localization for saved AI chat answers (display text only).

Runs only when the UI language is Arabic. Code blocks, inline code and URLs are left
exactly as written; only ASCII 0-9 outside those spans become Arabic-Indic digits.
Western/other languages are returned unchanged.
"""
from __future__ import annotations

import re

_AR_DIGITS = str.maketrans("0123456789", "٠١٢٣٤٥٦٧٨٩")

_FENCED = re.compile(r"```.*?(?:```|$)", re.S)
_INLINE = re.compile(r"`[^`\n]+`")
_URL = re.compile(r"\b(?:https?://|www\.)[^\s)]+", re.I)


def _protected_mask(text: str) -> list[bool]:
    n = len(text)
    mask = [False] * n
    for m in _FENCED.finditer(text):
        for i in range(m.start(), m.end()):
            mask[i] = True
    for m in _INLINE.finditer(text):
        if any(mask[i] for i in range(m.start(), m.end())):
            continue  # inside a fenced block: the fence already protects it
        for i in range(m.start(), m.end()):
            mask[i] = True
    for m in _URL.finditer(text):
        for i in range(m.start(), m.end()):
            mask[i] = True
    return mask


def localize_answer(text: str, lang: str) -> str:
    if not text or lang != "ar":
        return text
    mask = _protected_mask(text)
    chars = list(text)
    for i, ch in enumerate(chars):
        if not mask[i] and ch in "0123456789":
            chars[i] = ch.translate(_AR_DIGITS)
    return "".join(chars)
