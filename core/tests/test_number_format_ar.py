from django.test import TestCase


class NumberFormatHelperTest(TestCase):
    def test_localize_digits(self):
        from core.utils.number_format import localize_digits

        self.assertEqual(localize_digits("123", "ar"), "١٢٣")
        self.assertEqual(localize_digits("1,234.56", "ar"), "١,٢٣٤.٥٦")
        self.assertEqual(localize_digits("123", "en"), "123")
        self.assertEqual(localize_digits("0", "ar"), "٠")

    def test_to_western_digits(self):
        from core.utils.number_format import to_western_digits

        self.assertEqual(to_western_digits("١٢٣"), "123")
        self.assertEqual(to_western_digits("۱۲۳"), "123")
        self.assertEqual(to_western_digits("a1b2"), "a1b2")

    def test_fmt_number_and_pct(self):
        from core.utils.number_format import fmt_number, fmt_pct

        self.assertEqual(fmt_number(1234.5, "ar"), "١,٢٣٤.٥٠")
        self.assertEqual(fmt_number(1234.5, "en"), "1,234.50")
        self.assertEqual(fmt_pct(12.34, "ar"), "١٢.٣٪")
        self.assertEqual(fmt_pct(12.34, "en"), "12.3%")


class AnswerDigitsTest(TestCase):
    def test_arabic_localizes_only_free_text(self):
        from ai.views.ai_chat.ai_chat_core_views.answer_digits import localize_answer

        t = (
            "Your balance is 12345.67 EGp.\n"
            "```python\nx = 123\nurl = 'http://a.b/1'\n```\n"
            "See https://example.com/123 for more. Code `a=45` here."
        )
        out = localize_answer(t, "ar")
        self.assertIn("١٢٣٤٥.٦٧", out)
        self.assertIn("x = 123", out)
        self.assertIn("http://a.b/1", out)
        self.assertIn("https://example.com/123", out)
        self.assertIn("a=45", out)

    def test_non_arabic_unchanged(self):
        from ai.views.ai_chat.ai_chat_core_views.answer_digits import localize_answer

        t = "Balance 12345.67, see https://x.com/1 and `a=2`."
        self.assertEqual(localize_answer(t, "en"), t)
        self.assertEqual(localize_answer(t, "fr"), t)

    def test_empty_and_none_safe(self):
        from ai.views.ai_chat.ai_chat_core_views.answer_digits import localize_answer

        self.assertEqual(localize_answer("", "ar"), "")
        self.assertEqual(localize_answer("123", "ar"), "١٢٣")


class IncomeExcelArabicFormatTest(TestCase):
    def test_set_arabic_prefixes_number_format(self):
        from openpyxl import Workbook

        from core.reports.income_export import excel_style

        wb = Workbook()
        ws = wb.active
        excel_style.set_arabic(True)
        try:
            c = excel_style.put(ws, 1, 1, 1234.5, "money")
            self.assertTrue(c.number_format.startswith("[$-2000401]"))
            self.assertIsInstance(c.value, float)
            p = excel_style.put(ws, 2, 1, 0.123, "pct")
            self.assertTrue(p.number_format.startswith("[$-2000401]"))
        finally:
            excel_style.set_arabic(False)
        c2 = excel_style.put(ws, 3, 1, 7, "count")
        self.assertEqual(c2.number_format, "0")


class AiMonthLabelArabicTest(TestCase):
    def test_arabic_year_localized(self):
        from ai.services.query_engine.labels import month_label

        self.assertEqual(month_label("ar", 2026, 7), "يوليو ٢٠٢٦")
        self.assertEqual(month_label("en", 2026, 7), "July 2026")
