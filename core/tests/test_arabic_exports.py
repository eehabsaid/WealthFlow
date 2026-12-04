"""Arabic digits and month names in generated files and screens. Display only: stored values never change."""
import datetime
from io import BytesIO
from pathlib import Path

from django.conf import settings
from django.test import SimpleTestCase
from openpyxl import Workbook
from openpyxl import load_workbook
from pypdf import PdfReader

from ai.services.exports import arabic_digits as ad
from ai.services.exports.builders.pdf import _build as _build_pdf
from ai.services.exports.builders.text import _build_csv, _build_txt
from ai.services.exports.document import ExportDocument, parse_markdown
from core.utils.date_formatter import month_name


def _read(path):
    return (Path(settings.BASE_DIR) / path).read_text(encoding="utf-8")


def _document(lang):
    return ExportDocument(title="تقرير 2026", question="", generated="", lang=lang, source="",
                          blocks=parse_markdown("| الشهر | المبلغ |\n|---|---|\n| يناير 2026 | 1,234.50 |"))


class ArabicTextRuleTest(SimpleTestCase):
    def test_numbers_get_arabic_digits_and_separators(self):
        self.assertEqual(ad.arabic_text("1,234.50 و 57.8%"), "١٬٢٣٤٫٥٠ و ٥٧٫٨٪")

    def test_identifiers_and_links_are_left_alone(self):
        for value in ("24K", "qwen2.5:7b", "https://x.com/1", "a1@b.com"):
            self.assertEqual(ad.arabic_text(value), value)

    def test_html_keeps_tags_styles_and_code(self):
        page = '<style>a{w:1px}</style><p id="s1">5</p><code>7</code>'
        self.assertEqual(ad.arabic_html(page), '<style>a{w:1px}</style><p id="s1">٥</p><code>7</code>')

    def test_month_name_only_changes_for_arabic(self):
        self.assertEqual(month_name("January", "ar"), "يناير")
        self.assertEqual(month_name("January", "fr"), "January")


class ArabicWorkbookTest(SimpleTestCase):
    def _workbook(self):
        wb = Workbook()
        wb.active.append([1234.5, datetime.date(2026, 1, 5), "عام 2026", "=SUM(A1:A1)"])
        return wb

    def test_numbers_stay_numeric_and_formulas_untouched(self):
        wb = self._workbook()
        ad.localize_workbook(wb, "ar")
        buf = BytesIO()
        wb.save(buf)
        number, date, text, formula = next(load_workbook(buf).active.iter_rows())
        self.assertEqual(number.value, 1234.5)
        self.assertTrue(number.number_format.startswith(ad.EXCEL_PREFIX))
        self.assertTrue(date.number_format.startswith(ad.EXCEL_PREFIX))
        self.assertEqual(text.value, "عام ٢٠٢٦")
        self.assertEqual(formula.value, "=SUM(A1:A1)")

    def test_other_languages_unchanged(self):
        wb = self._workbook()
        ad.localize_workbook(wb, "en")
        self.assertEqual(wb.active["A1"].number_format, "General")
        self.assertEqual(wb.active["C1"].value, "عام 2026")


class ArabicTextExportTest(SimpleTestCase):
    def test_pdf_draws_arabic_digits_only_for_arabic(self):
        for lang, expected in (("ar", True), ("en", False)):
            text = "".join(p.extract_text() for p in PdfReader(BytesIO(_build_pdf(_document(lang), lang))).pages)
            self.assertEqual(any("\u0660" <= c <= "\u0669" for c in text), expected, lang)

    def test_csv_keeps_western_digits(self):
        out = _build_csv(_document("ar"), "ar").decode("utf-8-sig")
        self.assertIn("يناير 2026", out)
        self.assertNotRegex(out, "[٠-٩]")

    def test_txt_uses_arabic_digits(self):
        self.assertNotRegex(_build_txt(_document("ar"), "ar").decode("utf-8"), "[0-9]")


class ArabicScreenWiringTest(SimpleTestCase):
    def test_display_scripts_load_after_formatting(self):
        partial = _read("templates/partials/scripts/02_reports_app_shell.html")
        order = [partial.index(f"js/app/{name}") for name in (
            "formatting.js", "arabic_display/text.js", "arabic_display/observer.js", "arabic_display/input.js")]
        self.assertEqual(order, sorted(order))

    def test_passwords_are_never_converted_and_csv_dates_stay_western(self):
        self.assertIn('target.type !== "password"', _read("static/js/app/arabic_display/input.js"))
        self.assertIn("toWesternDigits(formatDate(e.date))", _read("static/js/expenses/reports.js"))

    def test_salary_table_translates_month_label(self):
        self.assertIn("salaryMonthLabel(e.month)", _read("static/js/salary/table.js"))
