"""Net worth and cash flow training questions: more kinds, all four languages, never a test kind."""

import random
from datetime import date
from unittest.mock import patch

from django.test import SimpleTestCase

from ai.training.services import phrasing
from core.ai_pack.training_families import overview

NOW = {"net_worth": 1000, "liquid_cash": 400, "certificates": 300, "gold": 200, "fixed_assets": 100}


class OverviewFamilyTest(SimpleTestCase):
    def test_net_worth_and_cash_flow_kinds(self):
        projected = lambda user, months=1: (date(2027, months, 28), {"starting_balance": 50, "projected_balance": 70 + months})
        with patch.object(overview, "_now", return_value=NOW), patch.object(overview, "_projection", projected):
            cases = overview.train(None, phrasing.LANGS, random.Random(1))
        by_key = {c.key: c for c in cases}
        self.assertEqual(by_key["networth_share:gold"].expected["values"], ["200.00", "20.00"])
        self.assertEqual(by_key["networth_without:gold"].expected["values"], ["800.00"])
        self.assertEqual(by_key["networth_pair:liquid_cash:gold"].expected["values"], ["600.00"])
        self.assertEqual(by_key["cash_change:2027-12-28"].expected["values"], ["50.00", "82.00"])
        self.assertIn("networth_breakdown|ar0", by_key)
        self.assertFalse([k for k in by_key if k.startswith(("eval:", "networth_part", "cash_now"))])
        self.assertGreater(len(cases), 80)
