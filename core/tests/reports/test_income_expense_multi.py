"""Income Analytics: expenses as a source (never counted as income) and the Multi-Year mode."""
from datetime import date
from decimal import Decimal

from django.contrib.auth.models import User
from django.test import TestCase

from core.models import Company, Currency, Expense, ExpenseCategory, SalaryEntry


class IncomeExpenseMultiTests(TestCase):
    def setUp(self):
        self.user = User.objects.create_user(username="ie_owner", password="pw123456")
        self.other = User.objects.create_user(username="ie_other", password="pw123456")
        Currency.objects.get_or_create(owner=self.user, code="EGP", defaults={"name": "Egyptian Pound"})
        co = Company.objects.create(owner=self.user, name="Acme", display_name="Acme")
        for year, paid in ((2023, "1000"), (2024, "2000"), (2025, "3000")):
            SalaryEntry.objects.create(company=co, year=year, month="March", paid=Decimal(paid),
                                       expected=Decimal(paid), bonus=Decimal("0"))
        food, _ = ExpenseCategory.objects.get_or_create(owner=self.user, name="Food")
        for d, amt in ((date(2022, 5, 1), "400"), (date(2025, 3, 2), "250"), (date(2025, 3, 9), "50")):
            Expense.objects.create(owner=self.user, date=d, year=d.year, month=d.month, category=food,
                                   amount=Decimal(amt), amount_base=Decimal(amt))
        oc, _ = ExpenseCategory.objects.get_or_create(owner=self.other, name="Other")
        Expense.objects.create(owner=self.other, date=date(2025, 3, 1), year=2025, month=3, category=oc,
                               amount=Decimal("9999"), amount_base=Decimal("9999"))
        self.client.force_login(self.user)

    def api(self, **qs):
        return self.client.get("/api/reports/income/?" + "&".join(f"{k}={v}" for k, v in qs.items())).json()

    def test_expense_is_a_source_but_not_income(self):
        d = self.api(mode="off", year="2025")
        self.assertIn("expense", [s["id"] for s in d["sources"]])
        self.assertEqual(d["stats_a"]["total"], 3000)
        self.assertEqual(d["stats_a"]["expense"], 300)
        self.assertEqual(d["stats_a"]["net"], 2700)
        g = next(x for x in d["groups"] if x["source"] == "expense")
        self.assertEqual((g["amount_a"], g["count_a"]), (300, 2))
        self.assertEqual(g["items"][0]["key"], "Food")

    def test_expense_source_can_be_deselected_and_is_owner_scoped(self):
        d = self.api(mode="off", year="2025", sources="salary")
        self.assertEqual(d["stats_a"]["expense"], 0)
        self.assertFalse(any(x["source"] == "expense" for x in d["groups"]))

    def test_years_available_include_expense_only_years(self):
        self.assertIn(2022, self.api()["years_available"])

    def test_yoy_compares_expenses(self):
        d = self.api(mode="yoy", ya="2025", yb="2024")
        self.assertEqual((d["grand"]["expense_a"], d["grand"]["expense_b"]), (300, 0))
        self.assertEqual((d["grand"]["saving_a"], d["grand"]["saving_b"]), (5300, 2600))

    def test_saving_ignores_filters(self):
        d = self.api(mode="off", year="2025", sources="salary", months="1")
        self.assertEqual(d["stats_a"]["saving"], 5300)

    def test_multi_all_years_by_default(self):
        d = self.api(mode="multi")
        self.assertEqual([x["year"] for x in d["series"]], [2025, 2024, 2023, 2022])

    def test_multi_selected_years_series_and_groups(self):
        d = self.api(mode="multi", years="2025,2023,2024")
        s = {x["year"]: x for x in d["series"]}
        self.assertEqual([x["year"] for x in d["series"]], [2025, 2024, 2023])
        self.assertEqual((s[2025]["total"], s[2024]["total"], s[2023]["total"]), (3000, 2000, 1000))
        self.assertEqual((s[2025]["expense"], s[2025]["net"]), (300, 2700))
        # Total saving = every income − every expense since the first record (2022: −400, then +1000, +2000, +2700)
        self.assertEqual([s[y]["saving"] for y in (2023, 2024, 2025)], [600, 2600, 5300])
        sal = next(g for g in d["groups"] if g["source"] == "salary")
        self.assertEqual(sal["amounts"], [3000, 2000, 1000])
        self.assertEqual((sal["amount_a"], sal["amount_b"]), (3000, 2000))
        self.assertEqual(sal["items"][0]["amounts"], [3000, 2000, 1000])
        self.assertEqual(d["grand"]["total_a"], 3000)

    def test_multi_months_filter_and_exports(self):
        d = self.api(mode="multi", years="2025,2024", months="1,2")
        self.assertEqual([x["total"] for x in d["series"]], [0, 0])
        for fmt, ctype in (("xlsx", "spreadsheetml"), ("pdf", "pdf")):
            r = self.client.get(f"/api/reports/income/export/?format={fmt}&mode=multi&years=2025,2024,2023")
            self.assertEqual(r.status_code, 200)
            self.assertIn(ctype, r["Content-Type"])
