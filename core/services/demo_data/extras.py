"""A few records, through the app's API, for pages the source account leaves empty."""

from core.models import AssetRental, Bank, Company, Currency, PerDiem
from core.services.demo_data.context import DemoDataError

EXTRA_BANK = "Union Gulf Bank"  # own bank, so copied balances are never touched


def _funding(ctx, code: str, title: str, amount: int) -> int:
    payload = {"title": title, "balance_type": "cash", "bank_id": ctx.ids["bank"],
               "currency_id": ctx.ids[code], "amount": amount, "notes": "Demo opening balance"}
    return ctx.post("/api/balance/", payload, "Balance accounts")["id"]


def _money_pages(ctx) -> None:
    savings = _funding(ctx, "EGP", "Demo Savings Account", 3100000)
    dollars = _funding(ctx, "USD", "Demo USD Account", 1500)
    company = Company.objects.filter(owner=ctx.user, is_active=True).order_by("order", "pk").first()
    if company and not PerDiem.objects.filter(company__owner=ctx.user).exists():
        for months_ago, amount in ((5, 600), (3, 900), (1, 450)):
            when = ctx.day(months_ago, 12)
            ctx.post("/api/per-diems/", {
                "company_id": company.pk, "year": when.year, "date": when.isoformat(),
                "currency_id": ctx.ids["USD"], "amount": amount, "bank_id": ctx.ids["bank"],
                "notes": "Business trip",
            }, "Per diems")
    for months_ago, amount in ((6, 51000), (2, 25500)):
        ctx.post("/api/currency-exchanges/", {
            "exchange_date": ctx.iso(months_ago, 15), "from_balance_id": savings, "to_balance_id": dollars,
            "from_amount": amount, "notes": "Foreign currency savings",
        }, "Currency exchanges")
    for months_ago in (4, 1):
        ctx.post("/api/credit-card-payments/", {
            "payment_date": ctx.iso(months_ago, 24), "bank_id": ctx.ids["bank"], "payment_method": "Bank Transfer",
            "card_label": "Demo card", "amount_base": 3200 + months_ago * 400,
        }, "Card payments")


def _asset(ctx, name, kind, months_ago, price, value, **details) -> int:
    payload = {
        "name": name, "asset_type": kind, "purchase_date": ctx.iso(months_ago, 10), "purchase_price": price,
        "current_market_value": value, "last_valuation_date": ctx.iso(1, 20),
        "purchase_currency_id": ctx.ids["EGP"],
        "purchase_payments": [{"payment_method": "Bank Transfer", "bank_id": ctx.ids["bank"], "amount": price}],
        **details,
    }
    return ctx.post("/api/fixed-assets/", payload, "Fixed assets")["id"]


def _rented_flat_and_car(ctx) -> None:
    flat = _asset(
        ctx, "Rented studio", "Real Estate", 30, 1900000, 2350000,
        real_estate_details={"country": "Egypt", "governorate": "Cairo", "city": "New Cairo", "rooms": 1},
        mortgage_details={"loan_amount": 1100000, "remaining_balance": 820000, "monthly_installment": 14500,
                          "interest_rate": 18, "start_date": ctx.iso(30), "end_date": ctx.iso(-90)},
        rental_details={"monthly_rent": 11000, "occupancy_rate": 100, "tenant_name": "Demo tenant",
                        "contract_start": ctx.iso(9), "contract_end": ctx.iso(-15, 28),
                        "receive_method": "Bank Transfer", "bank_id": ctx.ids["bank"]},
    )
    for months_ago in range(6, 0, -1):
        ctx.post(f"/api/fixed-assets/{flat}/rent-receipts/", {
            "period": ctx.day(months_ago).strftime("%Y-%m"), "amount": 11000,
            "received_date": ctx.iso(months_ago, 5),
        }, "Rent receipts")
    _asset(
        ctx, "Family car", "Vehicles", 20, 950000, 820000,
        vehicle_details={"brand": "Toyota", "model": "Corolla", "year": 2024, "plate_number": "DEMO 4821",
                         "license_expiry_date": ctx.ahead(24)},
        insurance=[{"company": "Demo Insurance", "policy_number": "DEMO-MV-1", "expiry_date": ctx.ahead(31),
                    "premium": 9800}],
        maintenance=[{"date": ctx.iso(3, 8), "type": "Periodic service", "cost": 4200}],
    )


def add_extras(ctx) -> None:
    if Bank.objects.filter(owner=ctx.user, name=EXTRA_BANK).exists():
        return
    ctx.ids.update(Currency.objects.filter(owner=ctx.user, code__in=("EGP", "USD")).values_list("code", "pk"))
    if not {"EGP", "USD"} <= ctx.ids.keys():
        raise DemoDataError("Extra demo records need the EGP and USD currencies.")
    ctx.ids["bank"] = ctx.post("/api/banks/", {"name": EXTRA_BANK}, "Banks")["id"]
    _money_pages(ctx)
    if not AssetRental.objects.filter(asset__owner=ctx.user).exists():
        _rented_flat_and_car(ctx)
