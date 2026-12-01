"""Branded exports: Summary sheet first, one header style everywhere, per-employer sheets kept, PDF report structure."""

import json
from io import BytesIO

import openpyxl
from django.contrib.auth import get_user_model
from django.test import TestCase

from core.models import Company, Expense, ExpenseCategory
from core.reports.excel_main_generator import generate_excel

NAVY = "FF0D1530"


class ExcelBrandTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        cls.user = get_user_model().objects.create_user("brand_user", password="x")
        Company.objects.create(owner=cls.user, name="Acme", display_name="Acme", order=1)
        Company.objects.create(owner=cls.user, name="Acme (2)", display_name="Acme (2)", order=2)

    def workbook(self):
        buf = BytesIO()
        generate_excel(self.user, buf)
        buf.seek(0)
        return openpyxl.load_workbook(buf)

    def test_summary_sheet_is_first_and_employer_sheets_are_kept(self):
        wb = self.workbook()
        self.assertEqual(wb.sheetnames[0], "Summary")
        self.assertIn("Acme", wb.sheetnames)
        self.assertIn("Acme (2)", wb.sheetnames)

    def test_every_sheet_has_the_same_header_style_filter_and_frozen_row(self):
        wb = self.workbook()
        for ws in wb.worksheets:
            if ws.title == "Summary":
                continue
            header = ws["A1"]
            self.assertEqual(header.fill.fgColor.rgb, NAVY, ws.title)
            self.assertTrue(header.font.b, ws.title)
            self.assertEqual(header.font.color.rgb, "FFFFFFFF", ws.title)
            self.assertIsNotNone(ws.auto_filter.ref, ws.title)
            self.assertIsNotNone(ws.freeze_panes, ws.title)

    def test_summary_references_each_employer_total(self):
        ws = self.workbook()["Summary"]
        formulas = [c.value for row in ws.iter_rows() for c in row if isinstance(c.value, str) and c.value.startswith("=")]
        self.assertTrue(any("'Acme (2)'!" in f for f in formulas))


class PdfReportTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        cls.user = get_user_model().objects.create_user("pdf_user", password="x")
        cat = ExpenseCategory.objects.create(owner=cls.user, name="Food")
        for i in range(60):
            Expense.objects.create(
                owner=cls.user, date=f"2026-11-{(i % 27) + 1:02d}", year=2026, month=11, category=cat,
                description="5 liters of milk and a very long description that must wrap and not be cut mid-word",
                amount=10 + i, amount_base=10 + i,
            )

    def post(self, body):
        self.client.force_login(self.user)
        return self.client.post("/api/reports/generate/", data=json.dumps(body), content_type="application/json")

    def test_monthly_pdf_is_generated_with_page_footer(self):
        res = self.post({"type": "monthly", "year": 2026, "month": 11, "lang": "en"})
        self.assertEqual(res.status_code, 200)
        self.assertTrue(res.content.startswith(b"%PDF"))
        from pypdf import PdfReader

        reader = PdfReader(BytesIO(res.content))
        self.assertGreaterEqual(len(reader.pages), 2)
        text = reader.pages[-1].extract_text()
        self.assertIn("Page %d of %d" % (len(reader.pages), len(reader.pages)), text)
        self.assertNotIn("5 liters of mil\n", text)

    def test_arabic_yearly_pdf_is_generated(self):
        res = self.post({"type": "yearly", "year": 2026, "lang": "ar"})
        self.assertEqual(res.status_code, 200)
        self.assertTrue(res.content.startswith(b"%PDF"))
