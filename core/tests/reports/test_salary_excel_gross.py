"""Salary Excel sheet: Gross column sits right after Net (Expected); totals, Remaining and BALANCE refs follow the new letters."""
import io
from decimal import Decimal

from django.contrib.auth.models import User
from django.test import TestCase
from openpyxl import Workbook, load_workbook

from core.models import Company, SalaryEntry
from core.reports.excel_main_generator import generate_excel
from core.reports.excel_salary_builder import build_salary_sheet


class SalaryExcelGrossTests(TestCase):
    def setUp(self):
        self.user = User.objects.create_user(username="xl_owner", password="pw123456")
        self.co = Company.objects.create(owner=self.user, name="Acme", display_name="Acme")
        for month, gross in (("January", Decimal("13000")), ("February", None), ("March", Decimal("13500"))):
            SalaryEntry.objects.create(
                company=self.co, year=2025, month=month, expected=Decimal("10000"),
                paid=Decimal("10000"), bonus=Decimal("500") if month == "March" else Decimal("0"), gross=gross,
            )

    def _sheet(self):
        ws = Workbook().active
        build_salary_sheet(ws, self.co, list(self.co.salary_entries.all()))
        return ws

    def test_header_order_net_then_gross(self):
        ws = self._sheet()
        self.assertEqual(
            [ws.cell(row=1, column=c).value for c in range(1, 8)],
            ["Year", "Month", "Net", "Gross", "Paid (Salary + Bonus)", "Remaining", "Bonus"],
        )

    def test_rows_and_formulas_use_shifted_columns(self):
        ws = self._sheet()
        # row 4 = year label, rows 5-7 = Jan/Feb/Mar, row 8 = year total, row 9 = grand total
        self.assertEqual(ws["D5"].value, 13000.0)
        self.assertIsNone(ws["D6"].value)  # month without gross stays empty
        self.assertEqual(ws["E5"].value, 10000.0)
        self.assertEqual(ws["F5"].value, "=IF(C5>E5,C5-E5,0)")
        self.assertEqual(ws["G7"].value, 500.0)
        self.assertEqual(ws["D8"].value, "=SUM(D5:D7)")
        self.assertEqual(ws["E8"].value, "=SUM(E5:E7)")
        self.assertEqual(ws["G8"].value, "=SUM(G5:G7)")
        self.assertEqual(ws["B8"].value, '=COUNTIF(E5:E7, "<> 0.00")')
        self.assertEqual(ws["D9"].value, "=D8")
        self.assertEqual(ws["E9"].value, "=E8")
        self.assertEqual(ws["F9"].value, "=E9-C9")
        self.assertEqual(ws["G9"].value, "=G8")

    def test_full_workbook_balance_sheet_reads_paid_and_bonus_letters(self):
        buf = generate_excel(self.user, lang="en")
        wb = load_workbook(io.BytesIO(buf.getvalue()))
        self.assertIn("Acme", wb.sheetnames)
        formulas = [
            c.value for row in wb["BALANCE"].iter_rows() for c in row
            if isinstance(c.value, str) and "Acme!" in c.value
        ]
        self.assertTrue(any("Acme!E9" in f and "Acme!G9" in f for f in formulas), formulas)
        self.assertFalse(any("Acme!D9" in f or "Acme!F9" in f for f in formulas), formulas)
