from datetime import datetime
from decimal import Decimal

from django.db import transaction
from core.models import Company, SalaryEntry
from core.services.salary.bonus_service import adjust_salary_balance, apply_bonus_change

MONTH_ORDER = ["January", "February", "March", "April", "May", "June",
               "July", "August", "September", "October", "November", "December"]

class SalaryService:
    @transaction.atomic
    def generate_current_month_salaries(self, owner, company_id: int = None) -> dict:
        current_year = datetime.now().year
        current_month = MONTH_ORDER[datetime.now().month - 1]

        companies = Company.objects.filter(owner=owner, is_active=True)
        if company_id:
            companies = companies.filter(id=company_id)

        created = 0
        skipped = 0
        for company in companies:
            # Check if entry already exists
            exists = SalaryEntry.objects.filter(
                company=company, year=current_year, month=current_month
            ).exists()
            if exists:
                skipped += 1
                continue
            # Create new entry
            SalaryEntry.objects.create(
                company=company,
                year=current_year,
                month=current_month,
                expected=company.current_salary_amount,
                gross=company.current_gross_amount,
                paid=0,
                bonus=0,
                notes="",
            )
            created += 1

        return {"created": created, "skipped": skipped}

    @transaction.atomic
    def mark_salary_paid(self, salary_id: int, mark_paid: bool, owner) -> dict:
        salary = SalaryEntry.objects.select_related("company").get(id=salary_id, company__owner=owner)

        if mark_paid and salary.paid == 0:
            # Mark as PAID
            salary.paid = salary.expected
            adjust_salary_balance(salary.company, owner, salary.expected)
            salary.save()
            return {"success": True, "message": "Salary marked as paid. Bank balance updated."}

        elif not mark_paid and salary.paid > 0:
            # REVERSE payment
            amount_to_reverse = salary.paid
            salary.paid = Decimal("0.00")
            adjust_salary_balance(salary.company, owner, -amount_to_reverse)
            salary.save()
            return {"success": True, "message": "Payment reversed. Bank balance adjusted."}

        return {"success": False, "message": "No change needed"}

    @transaction.atomic
    def update_salary(self, salary_id: int, data: dict, owner) -> SalaryEntry:
        entry = SalaryEntry.objects.select_related("company").get(id=salary_id, company__owner=owner)
        old_paid = entry.paid
        old_bonus = entry.bonus

        for field in ["year", "month", "expected", "paid", "bonus", "notes"]:
            if field in data:
                if field in ["expected", "paid", "bonus"]:
                    entry.__setattr__(field, Decimal(str(data[field] or 0)))
                else:
                    entry.__setattr__(field, data[field])

        if "gross" in data:
            g = data["gross"]
            entry.gross = Decimal(str(g)) if g not in (None, "") else None

        adjust_salary_balance(entry.company, owner, entry.paid - old_paid)

        entry.save()
        apply_bonus_change(entry, owner, old_bonus)
        return entry

    @transaction.atomic
    def delete_salary(self, salary_id: int, owner) -> None:
        entry = SalaryEntry.objects.select_related("company").get(id=salary_id, company__owner=owner)

        adjust_salary_balance(entry.company, owner, -(max(entry.paid, 0) + entry.bonus_deposited))

        entry.delete()


def get_current_monthly_salary(owner=None, year: int | None = None, month: str | None = None) -> float:
    """
    Centralized resolver for active monthly salary across all analytics, dashboards, and financial advisor services.

    Rules:
    1. If a paid SalaryEntry exists for the target/current month (year, month), return that paid amount (actual income received for the month).
    2. Else if a company is marked as is_active=True:
       a) Return latest paid SalaryEntry for that active company.
       b) Or expected SalaryEntry for current month for that active company.
       c) Or active company's current_salary_amount setting.
    3. Else (no active company and no paid salary entry for target/current month):
       Return 0.0 (user has resigned or has no active employment for this month).
    """
    try:
        if not year or not month:
            now = datetime.now()
            year = year or now.year
            month = month or MONTH_ORDER[now.month - 1]

        salary_qs = SalaryEntry.objects.all()
        company_qs = Company.objects.all()
        if owner is not None:
            salary_qs = salary_qs.filter(company__owner=owner)
            company_qs = company_qs.filter(owner=owner)

        # 1. Paid salary entry for current/specified year & month
        current_paid_entry = salary_qs.filter(year=year, month=month, paid__gt=0).first()
        if current_paid_entry:
            return float(current_paid_entry.paid)

        # 2. Check active company
        active_company = company_qs.filter(is_active=True).order_by("order", "id").first()
        if active_company:
            active_paid_entry = SalaryEntry.objects.filter(company=active_company, paid__gt=0).order_by("-year", "-id").first()
            if active_paid_entry:
                return float(active_paid_entry.paid)

            active_month_entry = SalaryEntry.objects.filter(company=active_company, year=year, month=month).first()
            if active_month_entry and float(active_month_entry.expected) > 0:
                return float(active_month_entry.expected)

            if float(active_company.current_salary_amount) > 0:
                return float(active_company.current_salary_amount)

    except Exception:
        pass

    # 3. No active company and no paid salary for current month -> 0.0 (Resigned / No active employment)
    return 0.0
