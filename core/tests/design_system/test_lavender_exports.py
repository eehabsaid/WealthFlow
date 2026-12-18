"""Real generated files (Word, PDF, Excel, HTML guide, report palette) carry the colours of the user's Lavender theme."""

import re
import zipfile
from io import BytesIO

from django.contrib.auth import get_user_model
from django.test import TestCase
from openpyxl import load_workbook
from pypdf import PdfReader

from ai.services.exports.builders.guide_html import build_guide_html
from ai.services.exports.document import ExportDocument, parse_markdown
from ai.services.exports.registry import get_format
from core.models import UserProfile
from core.reports.theme_palette import hex6
from core.services.themes import export_colors, reset_request_user, set_request_user

DAY, NIGHT = "lavender-mist", "lavender-mist-nightfall"
TABLE = "# Report\n\n| Month | Amount |\n|---|---|\n| Jan | 1,200 |\n| Feb | 900 |\n\n## Chapter\n\nText."
TABLE_AR = "# تقرير\n\n| الشهر | المبلغ |\n|---|---|\n| يناير | 1,200 |"


def _document(lang, markdown):
    return ExportDocument(title="Report", question="", generated="", lang=lang, source="", blocks=parse_markdown(markdown))


class LavenderGeneratedFileTests(TestCase):
    def _as(self, theme_id):
        user = get_user_model().objects.create_user(f"u_{theme_id}", "u@example.com", "pw-12345-Ab")
        UserProfile.objects.update_or_create(user=user, defaults={"preferred_theme": theme_id})
        token = set_request_user(user)
        self.addCleanup(reset_request_user, token)

    def _file(self, key, lang="en"):
        markdown = TABLE_AR if lang == "ar" else TABLE
        return get_format(key).builder(_document(lang, markdown), lang)

    def test_word_excel_pdf_and_html_use_the_users_theme_in_english_and_arabic(self):
        for theme_id in (DAY, NIGHT):
            self._as(theme_id)
            colors = export_colors(theme_id)
            brand = colors["brand"].upper()
            for lang in ("en", "ar"):
                docx = zipfile.ZipFile(BytesIO(self._file("docx", lang))).read("word/document.xml").decode()
                self.assertIn(f'w:fill="{brand}"', docx, f"{theme_id}/{lang} docx header")
                if lang == "ar":
                    self.assertIn("w:bidi", docx)
                sheet = load_workbook(BytesIO(self._file("xlsx", lang))).active
                fills = {c.fill.fgColor.rgb[-6:] for row in sheet.iter_rows() for c in row if c.fill and c.fill.fgColor.rgb}
                self.assertIn(brand, fills, f"{theme_id}/{lang} xlsx header")
                pdf = self._file("pdf", lang)
                self.assertTrue(pdf.startswith(b"%PDF"))
                self.assertIn(brand, self._pdf_colors(pdf), f"{theme_id}/{lang} pdf header")
            self.assertEqual(hex6("brand"), colors["brand"].upper())

    def test_html_guide_takes_the_theme_tokens(self):
        for theme_id, mode in ((DAY, "light"), (NIGHT, "dark")):
            self._as(theme_id)
            page = build_guide_html(_document("en", TABLE), "en").decode()
            self.assertIn(f"color-scheme:{mode}", page)
            self.assertIn("@media print", page)
            self.assertRegex(page, r"--accent:#[0-9a-f]{6}")

    @staticmethod
    def _pdf_colors(pdf):
        found = set()
        for page in PdfReader(BytesIO(pdf)).pages:
            stream = page.get_contents().get_data().decode("latin-1")
            for r, g, b in re.findall(r"([\d.]+) ([\d.]+) ([\d.]+) (?:rg|RG)", stream):
                found.add("".join(f"{round(float(v) * 255):02X}" for v in (r, g, b)))
        return found
