from django.conf import settings
from django.db import models

from core.models.budget import BUDGET_PERIOD_CHOICES


class BudgetPeriodSnapshot(models.Model):
    """The limit and the amount spent for one budget in one period (month,
    week or year), saved so past periods stay visible after the budget is
    edited or deleted. A period is frozen once it has ended."""

    owner = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.CASCADE,
        null=True, blank=True, related_name="budget_snapshots",
    )
    budget = models.ForeignKey(
        "Budget", on_delete=models.SET_NULL, null=True, blank=True, related_name="snapshots",
    )
    budget_name = models.CharField(max_length=200)
    category_name = models.CharField(max_length=200, blank=True)
    period = models.CharField(max_length=10, choices=BUDGET_PERIOD_CHOICES)
    period_start = models.DateField()
    period_end = models.DateField()
    currency_code = models.CharField(max_length=10, blank=True)
    limit_base = models.DecimalField(max_digits=14, decimal_places=2, default=0)
    spent_base = models.DecimalField(max_digits=14, decimal_places=2, default=0)
    is_final = models.BooleanField(default=False, help_text="The period has ended; values no longer change.")
    is_estimated = models.BooleanField(
        default=False, help_text="First saved after the period ended, so the limit at the time is not known.",
    )
    captured_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["-period_start", "budget_name"]
        constraints = [
            models.UniqueConstraint(fields=["owner", "budget", "period_start"], name="uniq_budget_period_snapshot"),
        ]

    def to_dict(self):
        limit = float(self.limit_base or 0)
        spent = float(self.spent_base or 0)
        return {
            "id": self.id,
            "budget_id": self.budget_id,
            "budget_name": self.budget_name,
            "category_name": self.category_name,
            "period": self.period,
            "period_start": self.period_start.isoformat(),
            "period_end": self.period_end.isoformat(),
            "currency_code": self.currency_code,
            "limit_base": limit,
            "spent_base": spent,
            "remaining_base": limit - spent,
            "percent_used": round((spent / limit) * 100, 1) if limit > 0 else 0.0,
            "alert_threshold_percent": self.budget.alert_threshold_percent if self.budget_id else 80,
            "is_final": self.is_final,
            "is_estimated": self.is_estimated,
        }

    def __str__(self):
        return f"{self.budget_name} {self.period_start.isoformat()}"
