"""UI consistency: page titles use a Bootstrap icon (no emoji); certificate rates show a % sign; closed rows are not inline-styled red."""

import re
from pathlib import Path

from django.test import SimpleTestCase

JS = Path(__file__).resolve().parents[3] / "static" / "js"
EMOJI = re.compile("[\U0001F300-\U0001FAFF\u2600-\u27BF]")


class PageTitleTests(SimpleTestCase):
    def test_no_emoji_in_page_titles(self):
        offenders = []
        for f in JS.rglob("*.js"):
            for m in re.finditer(r'class="page-title[^"]*"[^>]*>([^\n]{0,80})', f.read_text(encoding="utf-8")):
                if EMOJI.search(m.group(1)):
                    offenders.append(f"{f.relative_to(JS)}: {m.group(1)[:40]}")
        self.assertEqual(offenders, [])

    def test_budgets_page_has_a_title(self):
        self.assertIn('class="page-title"', (JS / "budgets" / "page.js").read_text(encoding="utf-8"))

    def test_settings_opens_on_companies(self):
        self.assertIn('let activeTab = "companies";', (JS / "settings" / "index.js").read_text(encoding="utf-8"))


class CertificateRowTests(SimpleTestCase):
    def test_interest_rate_has_percent_and_closed_row_has_no_inline_red(self):
        src = (JS / "bank_certificates" / "list_view.js").read_text(encoding="utf-8")
        self.assertIn("localizeDigits(c.interest_rate)", src)
        self.assertIn('"%"', src)
        self.assertNotIn("accent-red", src)
        self.assertIn("status-badge--closed", src)
