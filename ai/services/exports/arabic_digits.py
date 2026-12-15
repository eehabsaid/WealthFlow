"""Arabic digits for generated files (display only). One rule shared by Excel, Word, PDF, HTML and text exports.

Stored values are never changed: Excel keeps real numbers and dates and only gets an Arabic number format.
Words holding Latin letters (24K, model names), emails and links are identifiers and stay as written.
"""

from __future__ import annotations

import datetime
import re
from contextlib import contextmanager
from contextvars import ContextVar
from decimal import Decimal

_DIGITS = str.maketrans("0123456789", "٠١٢٣٤٥٦٧٨٩")
_SKIP_WORD = re.compile(r"[A-Za-z@]|://")
_NUMBER = re.compile(r"(?<![\d.,])(\d{1,3}(?:,\d{3})+|\d+)(\.\d+)?(?!\d|[.,]\d)(%)?", re.ASCII)
_WORDS = re.compile(r"(\s+)")
_HTML_KEEP = re.compile(r"(<(?:style|script|code|pre)\b.*?</(?:style|script|code|pre)>|<[^>]*>|&#?\w+;)", re.S | re.I)
_WESTERN = str.maketrans("٠١٢٣٤٥٦٧٨٩٫٬", "0123456789.,")
EXCEL_PREFIX = "[$-2000401]"       # Excel: show this cell's number or date with Arabic-Indic digits
_PDF_ACTIVE: ContextVar[bool] = ContextVar("wf_pdf_arabic_digits", default=False)


def _number(match: re.Match) -> str:
    whole, fraction, percent = match.group(1), match.group(2) or "", match.group(3)
    return whole.replace(",", "٬") + fraction.replace(".", "٫") + ("٪" if percent else "")


def _word(word: str, separators: bool) -> str:
    if _SKIP_WORD.search(word):
        return word
    if separators:
        word = _NUMBER.sub(_number, word)
    return word.translate(_DIGITS)


def arabic_text(text: str, separators: bool = True) -> str:
    return "".join(_word(part, separators) for part in _WORDS.split(text))


def to_western_digits(text: str) -> str:
    return text.translate(_WESTERN)


def arabic_html(page: str) -> str:
    """Visible text of an HTML page only: tags, attributes, styles, scripts and code keep their digits."""
    parts = _HTML_KEEP.split(page)
    return "".join(part if i % 2 else arabic_text(part) for i, part in enumerate(parts))


def excel_format(number_format: str) -> str:
    return number_format if number_format.startswith(EXCEL_PREFIX) else EXCEL_PREFIX + number_format


def localize_workbook(wb, lang: str, months: dict[str, str] | None = None) -> None:
    """Number/date cells get the Arabic format; text cells get Arabic digits. Formulas are left untouched."""
    if lang != "ar":
        return
    months = months or {}
    for ws in wb.worksheets:
        for row in ws.iter_rows():
            for cell in row:
                value = cell.value
                if isinstance(value, bool) or value is None:
                    continue
                if isinstance(value, str) and not value.startswith("="):
                    cell.value = months.get(value) or arabic_text(value)
                elif isinstance(value, (int, float, Decimal, datetime.date, datetime.time, str)):
                    cell.number_format = excel_format(cell.number_format)


def localize_docx(document, lang: str) -> None:
    """Every text run of a python-docx document: body, tables, headers and footers."""
    if lang != "ar":
        return
    roots = [document.element.body]
    for section in document.sections:
        roots += [section.header._element, section.footer._element]
    for root in roots:
        for node in root.iter("{http://schemas.openxmlformats.org/wordprocessingml/2006/main}t"):
            if node.text:
                node.text = arabic_text(node.text)


def _install_pdf_hook() -> None:
    """ReportLab draws every string (canvas and paragraph) through PDFTextObject._formatText: translate there, after
    bidi reordering, and only in fonts that really hold the Arabic digits (otherwise they would print as boxes)."""
    from reportlab.pdfbase.pdfmetrics import getFont
    from reportlab.pdfgen.textobject import PDFTextObject

    if getattr(PDFTextObject, "_wf_arabic_hook", False):
        return
    original = PDFTextObject._formatText  # type: ignore[reportAttributeAccessIssue]  # reportlab stubs do not expose the private _formatText hook point

    def format_text(self, text):
        if _PDF_ACTIVE.get() and isinstance(text, str):
            glyphs = getattr(getattr(getFont(self._fontname), "face", None), "charToGlyph", {})
            if all(ord(c) in glyphs for c in "٠١٢٣٤٥٦٧٨٩"):
                text = arabic_text(text, separators=all(ord(c) in glyphs for c in "٫٬٪"))
        return original(self, text)

    PDFTextObject._formatText = format_text  # type: ignore[reportAttributeAccessIssue]  # deliberate monkeypatch of a reportlab private; not in the stubs
    PDFTextObject._wf_arabic_hook = True  # type: ignore[reportAttributeAccessIssue]  # our own marker attribute; not in the stubs


@contextmanager
def pdf_arabic_digits(lang: str):
    """Wrap a ReportLab build: Arabic digits are drawn while it runs, for Arabic documents only."""
    _install_pdf_hook()
    token = _PDF_ACTIVE.set(lang == "ar")
    try:
        yield
    finally:
        _PDF_ACTIVE.reset(token)
