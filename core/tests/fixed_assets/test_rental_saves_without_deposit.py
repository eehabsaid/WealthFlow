from django.contrib.auth import get_user_model
from django.test import TestCase

from core.models import BalanceEntry, Currency, FixedAsset
from core.services.fixed_assets.property_service import _sync_asset_rental
from core.services.shared.base_currency import get_user_base_code

User = get_user_model()


class RentalContractDoesNotMoveMoneyTest(TestCase):
    """Rent reaches the balance only through "Rent received", never by saving the contract."""

    def test_create_edit_and_remove_leave_balance_alone(self):
        owner = User.objects.create_user(username="landlord", password="pass12345")
        code = get_user_base_code(owner)
        currency, _ = Currency.objects.get_or_create(owner=owner, code=code, defaults={"name": code})
        cash = BalanceEntry.objects.create(owner=owner, title="Cash", balance_type="Cash", currency=currency, amount=5000)
        flat = FixedAsset.objects.create(owner=owner, name="Flat", asset_type="Real Estate", purchase_date="2026-01-01", purchase_price=1)
        for rental in ({"monthly_rent": 900}, {"monthly_rent": 1200}, None):
            _sync_asset_rental(flat, rental)
            cash.refresh_from_db()
            self.assertEqual(cash.amount, 5000)
        self.assertEqual(BalanceEntry.objects.filter(owner=owner).count(), 1)
