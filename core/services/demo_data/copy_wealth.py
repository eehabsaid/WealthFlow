"""Fixed assets and their records, expenses, goals, planning and reminders."""

from core.models import (
    AssetAcquisitionCost, AssetFurniture, AssetPurchasePayment, AssetRenovation, AssetValuationHistory, Bank,
    BankCertificate, Budget, BudgetPeriodSnapshot, CardRenewalFee, Expense, FixedAsset, Goal, GoldDetails,
    OtherAssetDetails, RealEstateDetails, RecurringTransaction, ReminderLog, ReminderRule, SalaryEntry,
    Scenario, ScenarioEvent,
)

ASSET_NAMES = {"Gold": "Gold bar", "Real Estate": "Family apartment", "Other Assets": "Workstation laptop"}
FAKE_ADDRESS = {"country": "Egypt", "governorate": "Cairo", "city": "New Cairo", "district": "Fifth Settlement",
                "latitude": 30.0074, "longitude": 31.4913}


def _assets(cloner) -> None:
    source = cloner.source
    seen: dict = {}

    def asset(old, values):
        seen[old.asset_type] = seen.get(old.asset_type, 0) + 1
        values["name"] = f"{ASSET_NAMES.get(old.asset_type, old.asset_type)} {seen[old.asset_type]}"

    cloner.copy(FixedAsset, FixedAsset.objects.filter(owner=source), "Fixed assets", asset)
    cloner.copy(RealEstateDetails, RealEstateDetails.objects.filter(asset__owner=source), "Property details",
                lambda old, values: values.update(FAKE_ADDRESS))
    cloner.copy(GoldDetails, GoldDetails.objects.filter(asset__owner=source), "Gold details")
    cloner.copy(OtherAssetDetails, OtherAssetDetails.objects.filter(asset__owner=source), "Device details",
                lambda old, values: values.update(manufacturer="Demo", model="Pro 16", serial_number="DEMO-SN-001"))
    for model, label, text in (
            (AssetFurniture, "Furniture", None), (AssetRenovation, "Renovations", "description"),
            (AssetAcquisitionCost, "Acquisition costs", "description"),
            (AssetValuationHistory, "Valuations", None), (AssetPurchasePayment, "Purchase payments", None)):
        change = (lambda old, values: values.update(description=old.category)) if text else None
        cloner.copy(model, model.objects.filter(asset__owner=source), label, change)


def _expenses(cloner) -> None:
    linked = {"card_renewal_fee": CardRenewalFee, "asset_renovation": AssetRenovation,
              "asset_furniture": AssetFurniture, "asset_acquisition_cost": AssetAcquisitionCost}

    def expense(old, values):
        name = old.subcategory.name if old.subcategory else old.category.name if old.category else "Expense"
        values["description"] = f"{name} - {old.date:%d %b}"
        model = linked.get(old.source_type)
        if model:
            values["source_id"] = cloner.ids.get(model, {}).get(old.source_id)

    cloner.copy(Expense, Expense.objects.filter(owner=cloner.source), "Expenses", expense)


def _planning(cloner) -> None:
    source = cloner.source
    cloner.copy(Goal, Goal.objects.filter(owner=source), "Goals",
                lambda old, values: values.update(notes=f"{old.goal_type} goal"))
    cloner.copy(Scenario, Scenario.objects.filter(owner=source), "Scenarios")
    cloner.copy(ScenarioEvent, ScenarioEvent.objects.filter(scenario__owner=source), "Scenario events",
                lambda old, values: values.update(params=cloner.scrub.params(old.params or {})))
    cloner.copy(Budget, Budget.objects.filter(owner=source), "Budgets")
    cloner.copy(BudgetPeriodSnapshot, BudgetPeriodSnapshot.objects.filter(owner=source), "Budget history")
    cloner.copy(RecurringTransaction, RecurringTransaction.objects.filter(owner=source), "Recurring payments",
                lambda old, values: values.update(name="Family support"))
    cloner.copy(ReminderRule, ReminderRule.objects.filter(owner=source), "Reminder rules")
    related = {"BankCertificate": BankCertificate, "SalaryEntry": SalaryEntry, "Bank": Bank}

    def log(old, values):
        values["message"] = cloner.scrub.text(old.message)
        model = related.get(old.related_model)
        if model:
            values["related_id"] = cloner.ids.get(model, {}).get(old.related_id, old.related_id)

    cloner.copy(ReminderLog, ReminderLog.objects.filter(rule__owner=source), "Reminder log", log)


def copy_wealth(cloner) -> None:
    _assets(cloner)
    _expenses(cloner)
    _planning(cloner)
