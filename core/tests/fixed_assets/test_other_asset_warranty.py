from django.contrib.auth import get_user_model
from django.test import TestCase

from core.models import BalanceEntry, Currency, OtherAssetDetails
from core.services.shared.base_currency import get_user_base_code

User = get_user_model()


class OtherAssetWarrantyDateTest(TestCase):
    """Saving a device with a warranty date used to end in a server error."""

    def setUp(self):
        owner = User.objects.create_user(username="device_owner", password="pass12345")
        code = get_user_base_code(owner)
        currency, _ = Currency.objects.get_or_create(owner=owner, code=code, defaults={"name": code})
        BalanceEntry.objects.create(owner=owner, title="Cash", balance_type="cash", currency=currency, amount=5000)
        self.client.login(username="device_owner", password="pass12345")

    def test_warranty_date_is_saved(self):
        resp = self.client.post("/api/fixed-assets/", {
            "name": "Laptop", "asset_type": "Other Assets", "purchase_date": "2026-01-10",
            "purchase_price": 1000, "current_market_value": 900,
            "other_asset_details": {"category": "Computer / IT Equipment", "warranty_expiry": "2027-01-10"},
        }, content_type="application/json")
        self.assertIn(resp.status_code, (200, 201), resp.content)
        self.assertEqual(str(OtherAssetDetails.objects.get().warranty_expiry), "2027-01-10")
