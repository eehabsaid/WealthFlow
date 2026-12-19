"""Real generated Fixed Assets PDF and Excel reports carry the colours of the signed-in user's theme."""

import re
from datetime import date
from io import BytesIO

from django.contrib.auth import get_user_model
from django.test import TestCase
from openpyxl import load_workbook
from pypdf import PdfReader

from core.models import FixedAsset, UserProfile
from core.services.themes import export_colors, get_theme_registry

THEME_IDS = [theme["id"] for theme in get_theme_registry()]
PDF_URL = "/api/fixed-assets/reports/pdf/?scope=portfolio&lang=en"
EXCEL_URL = "/api/fixed-assets/reports/excel/?scope=portfolio&lang={lang}"


def _pdf_colors(pdf):
    found = set()
    for page in PdfReader(BytesIO(pdf)).pages:
        contents = page.get_contents()
        if contents is None:
            continue
        stream = contents.get_data().decode("latin-1")
        for r, g, b in re.findall(r"([\d.]+) ([\d.]+) ([\d.]+) (?:rg|RG)", stream):
            found.add("".join(f"{round(float(v) * 255):02X}" for v in (r, g, b)))
    return found


class FixedAssetExportThemeTests(TestCase):
    def setUp(self):
        self.user = get_user_model().objects.create_user("fa_theme", "fa@example.com", "pw-12345-Ab")
        self.client.force_login(self.user)
        for name in ("Theme Car", "Theme Flat"):
            FixedAsset.objects.create(
                owner=self.user,
                name=name,
                asset_type="Vehicles",
                status="Owned",
                purchase_date=date(2025, 1, 1),
                purchase_price=100000,
                current_market_value=120000,
            )

    def _choose_theme(self, theme_id):
        UserProfile.objects.update_or_create(user=self.user, defaults={"preferred_theme": theme_id})

    def test_pdf_uses_each_registered_theme_colours(self):
        for theme_id in THEME_IDS:
            self._choose_theme(theme_id)
            colors = export_colors(theme_id)
            response = self.client.get(PDF_URL)
            self.assertEqual(response.status_code, 200)
            self.assertTrue(response.content.startswith(b"%PDF"))
            found = _pdf_colors(response.content)
            for token in ("brand", "accent", "ink", "border", "zebra", "on-brand", "card", "muted", "positive"):
                self.assertIn(colors[token].upper(), found, f"{theme_id} PDF missing {token}")

    def test_excel_uses_each_registered_theme_colours(self):
        for theme_id in THEME_IDS:
            self._choose_theme(theme_id)
            colors = export_colors(theme_id)
            brand = colors["brand"].upper()
            accent = colors["accent"].upper()
            on_brand = colors["on-brand"].upper()
            for lang in ("en", "ar"):
                response = self.client.get(EXCEL_URL.format(lang=lang))
                self.assertEqual(response.status_code, 200)
                workbook = load_workbook(BytesIO(response.content))
                for sheet in workbook.worksheets:
                    header = sheet.cell(row=1, column=1)
                    self.assertEqual(header.fill.fgColor.rgb[-6:].upper(), brand, f"{theme_id}/{lang} {sheet.title} header fill")
                    self.assertEqual(header.font.color.rgb[-6:].upper(), on_brand, f"{theme_id}/{lang} {sheet.title} header font")
                    self.assertEqual(header.border.bottom.color.rgb[-6:].upper(), accent, f"{theme_id}/{lang} {sheet.title} accent line")
                    self.assertEqual(sheet.sheet_view.rightToLeft, lang == "ar", f"{theme_id}/{lang} {sheet.title} RTL")
                    self.assertEqual(sheet.freeze_panes, "A2")
                    self.assertTrue(sheet.auto_filter.ref)
                summary = workbook["Summary"]
                self.assertEqual(summary.sheet_properties.tabColor.rgb[-6:].upper(), brand)
                self.assertEqual(workbook["Sale"].sheet_properties.tabColor.rgb[-6:].upper(), accent)
                self.assertEqual(
                    workbook["Acquisition Costs"].sheet_properties.tabColor.rgb[-6:].upper(),
                    colors["cat-1"].upper(),
                )
                self.assertEqual(summary.cell(row=3, column=1).fill.fgColor.rgb[-6:].upper(), colors["zebra"].upper())
                fills = {
                    cell.fill.fgColor.rgb[-6:].upper()
                    for row in summary.iter_rows()
                    for cell in row
                    if cell.fill and cell.fill.fill_type == "solid" and cell.fill.fgColor.rgb
                }
                self.assertIn(colors["total-bg"].upper(), fills, f"{theme_id}/{lang} total row fill")
                if lang == "en":
                    self.assertEqual(summary.cell(row=2, column=5).number_format, "#,##0.00")
