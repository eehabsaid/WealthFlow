from django.test import SimpleTestCase

from core.services.balance.net_worth_service import NetWorthService


class GrossAssetSharesTest(SimpleTestCase):
    def test_shares_are_of_gross_assets_and_add_to_100(self):
        shares = NetWorthService._gross_shares({
            "gross_assets_base": 1000.0, "net_worth_base": 200.0,
            "allocation_values": {"type_cash": 100.0, "type_real_estate": 900.0},
        })
        self.assertEqual(shares, {"type_cash": 10.0, "type_real_estate": 90.0})
