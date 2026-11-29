"""Income Analytics exports: valid xlsx/pdf in all 4 languages (test DB)."""
from decimal import Decimal

from django.contrib.auth.models import User
from django.test import TestCase

from core.models import Company, Currency, SalaryEntry


def seed(user):
    cur, _ = Currency.objects.get_or_create(owner=user, code="EGP", defaults={"name": "Egyptian Pound"})
    co = Company.objects.create(owner=user, name="Acme", display_name="Acme")
    SalaryEntry.objects.create(
        company=co, year=2025, month="January", paid=Decimal("11000"),
        expected=Decimal("11000"), bonus=Decimal("0"),
    )
    SalaryEntry.objects.create(
        company=co, year=2025, month="February", paid=Decimal("12000"),
        expected=Decimal("12000"), bonus=Decimal("7000"),
    )
    return cur


class IncomeExportTests(TestCase):
    def setUp(self):
        self.user = User.objects.create_user(username="exp_owner", password="pw123456")
        seed(self.user)
        self.client.force_login(self.user)

    def test_xlsx_all_languages(self):
        for lang in ("en", "ar", "fr", "de"):
            r = self.client.get("/api/reports/income/export/", {"format": "xlsx", "lang": lang, "mode": "off", "year": "2025"})
            self.assertEqual(r.status_code, 200, lang)
            self.assertTrue(r["Content-Type"].startswith("application/vnd.openxmlformats"))
            self.assertIn(f"income_2025_{lang}.xlsx", r["Content-Disposition"])
            from io import BytesIO

            from openpyxl import load_workbook

            wb = load_workbook(BytesIO(r.content), read_only=True)
            self.assertEqual(len(wb.sheetnames), 3)
            if lang == "en":
                self.assertEqual(wb.sheetnames, ["Summary", "Breakdown", "Records"])
            if lang == "ar":
                self.assertEqual(wb.sheetnames[0], "الملخص")
            ws = wb.worksheets[0]
            values = [c.value for row in ws.iter_rows(min_row=5, max_row=8, max_col=2) for c in row]
            self.assertIn(30000.0, values)  # 11000 + 12000 salary + 7000 bonus
            wb.close()

    def test_pdf_all_languages(self):
        for lang in ("en", "ar", "fr", "de"):
            r = self.client.get("/api/reports/income/export/", {"format": "pdf", "lang": lang, "mode": "off", "year": "2025"})
            self.assertEqual(r.status_code, 200, lang)
            self.assertEqual(r["Content-Type"], "application/pdf")
            self.assertTrue(r.content.startswith(b"%PDF"))
            self.assertIn(f"income_2025_{lang}.pdf".encode(), r["Content-Disposition"].encode())
            self.assertGreater(len(r.content), 2000)

    def test_xlsx_compare_mode_change_columns(self):
        r = self.client.get(
            "/api/reports/income/export/",
            {"format": "xlsx", "lang": "en", "mode": "yoy", "ya": "2025", "yb": "2025"},
        )
        self.assertEqual(r.status_code, 200)
        from io import BytesIO

        from openpyxl import load_workbook

        wb = load_workbook(BytesIO(r.content), read_only=True)
        ws = wb["Breakdown"]
        header = [c.value for c in next(ws.iter_rows(min_row=5, max_row=5))]
        self.assertIn("Change", header)
        wb.close()

    def test_xlsx_arabic_sheets_are_rtl(self):
        from io import BytesIO

        from openpyxl import load_workbook

        r = self.client.get("/api/reports/income/export/", {"format": "xlsx", "lang": "ar", "mode": "off", "year": "2025"})
        wb = load_workbook(BytesIO(r.content))
        self.assertTrue(all(ws.sheet_view.rightToLeft for ws in wb.worksheets))
        grand = [c.value for c in wb.worksheets[1][wb.worksheets[1].max_row]]
        self.assertEqual(grand[0], "إجمالي الدخل")
        self.assertEqual(grand[2], 30000.0)

    def test_pdf_month_compare(self):
        r = self.client.get(
            "/api/reports/income/export/",
            {"format": "pdf", "lang": "ar", "mode": "mom", "ma": "1", "mya": "2025", "mb": "2", "myb": "2025"},
        )
        self.assertEqual(r.status_code, 200)
        self.assertIn(b"income_2025-01_2025-02_ar.pdf", r["Content-Disposition"].encode())

    def test_bad_format_rejected(self):
        r = self.client.get("/api/reports/income/export/", {"format": "txt"})
        self.assertEqual(r.status_code, 400)

    def test_export_requires_auth(self):
        self.client.logout()
        r = self.client.get("/api/reports/income/export/", {"format": "xlsx"})
        self.assertEqual(r.status_code, 401)

    def test_pdf_page_label_is_shaped_for_arabic(self):
        import json
        from pathlib import Path

        from core.reports.income_export.pdf import page_label

        ar = json.loads((Path(__file__).resolve().parents[3] / "static" / "i18n" / "ar.json").read_text(encoding="utf-8"))
        text = page_label({"income_page": ar["income_page"]}, 2)
        self.assertRegex(text, r"[\uFB50-\uFDFF\uFE70-\uFEFF]")
        self.assertNotIn(ar["income_page"], text)
        self.assertIn("2", text)
