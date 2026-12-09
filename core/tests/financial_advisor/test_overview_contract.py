import re
from pathlib import Path

from django.conf import settings
from django.contrib.auth import get_user_model
from django.test import TestCase

from core.models import BalanceEntry, Currency

JS_DIR = Path(settings.BASE_DIR) / "static" / "js" / "financial_advisor" / "overview"


class OverviewContractTests(TestCase):
    def setUp(self):
        egp = Currency.objects.get_or_create(code="EGP", defaults={"symbol": "E", "name": "Pound"})[0]
        self.user = get_user_model().objects.create_user("ov_contract", password="x")
        BalanceEntry.objects.create(owner=self.user, title="Wallet", balance_type="cash", currency=egp, amount=50000)
        self.client.login(username="ov_contract", password="x")
        resp = self.client.get("/api/financial-advisor/overview/")
        self.assertEqual(resp.status_code, 200)
        self.payload = resp.json()

    def test_every_wealth_growth_field_the_js_reads_is_sent(self):
        js = (JS_DIR / "overview_cards_row3.js").read_text(encoding="utf-8")
        for field in set(re.findall(r"wealthGrowth\.([a-z_0-9]+)", js)):
            if field == "target_tab":
                continue
            self.assertIn(field, self.payload["wealth_growth"], field)

    def test_fabricated_cagr_is_gone(self):
        self.assertNotIn("cagr_3y", self.payload["wealth_growth"])

    def test_risk_block_matches_the_risk_tab(self):
        risk_tab = self.client.get("/api/financial-advisor/risk-analysis/").json()
        block = self.payload["risk"]
        self.assertTrue(block["has_data"])
        self.assertEqual(block["score"], risk_tab["risk_score"]["score"])
        self.assertEqual(block["level_key"], risk_tab["risk_score"]["level_key"])
        highest = max(risk_tab["breakdown"], key=lambda row: row["score"])
        self.assertEqual(block["highest_risk_category_key"], highest["label_key"])

    def test_risk_headline_is_the_weighted_sum_of_the_breakdown(self):
        risk_tab = self.client.get("/api/financial-advisor/risk-analysis/").json()
        weighted = sum(row["score"] * row["weight"] for row in risk_tab["breakdown"])
        self.assertAlmostEqual(risk_tab["risk_score"]["score"], weighted, delta=0.5)
        self.assertAlmostEqual(sum(row["weight"] for row in risk_tab["breakdown"]), 1.0, places=6)

    def test_goal_block_has_every_count_the_card_needs(self):
        for key in ("total", "completed", "on_track", "needs_attention", "delayed", "progress_pct"):
            self.assertIn(key, self.payload["goals"])

    def test_what_if_uses_the_headline_engine_and_flags_met_targets(self):
        risk_tab = self.client.get("/api/financial-advisor/risk-analysis/").json()
        headline = risk_tab["risk_score"]["score"]
        for item in risk_tab["sensitivities"]:
            self.assertEqual(item["current_score"], headline)
            self.assertLessEqual(item["projected_score"], headline)
            self.assertEqual(item["change"], round(item["projected_score"] - headline, 1))
            if item["already_met"]:
                self.assertEqual(item["change"], 0)
        gains = {a["title_key"]: a["improvement"] for a in risk_tab["priority_actions"]}
        by_action = {s["title_key"]: s for s in risk_tab["sensitivities"]}
        for improvement in gains.values():
            self.assertGreaterEqual(improvement, 0)
        self.assertTrue(by_action)
