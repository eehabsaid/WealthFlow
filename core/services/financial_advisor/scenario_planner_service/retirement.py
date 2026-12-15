from __future__ import annotations

from datetime import date
from typing import TYPE_CHECKING, Any, Dict

from .config import _to_float

if TYPE_CHECKING:
    from django.contrib.auth.models import User


class RetirementMixin:
    """Provides _compute_retirement_readiness(); mixed into ScenarioPlannerService."""

    # Contract provided by the composed ScenarioPlannerService (__init__.py);
    # declared for type checkers only (no runtime effect).
    if TYPE_CHECKING:
        config: Dict[str, Any]
        today: date
        user: User

    def _years_to_retirement(self, target_age: int) -> int | None:
        profile = getattr(self.user, "profile", None)
        birthday = getattr(profile, "birthday", None)
        if not birthday:
            return None
        age = self.today.year - birthday.year - ((self.today.month, self.today.day) < (birthday.month, birthday.day))
        return max(0, target_age - age)

    def _compute_retirement_readiness(
        self, investable_12m: float, avg_monthly_expenses: float, target_age: int | None = None
    ) -> Dict[str, Any]:
        """Display-only readiness: investable assets (cash, banks, certificates, gold) against the nest egg.

        required_nest_egg = annual expenses / withdrawal rate (advisor config). Homes and vehicles are not
        investable, so they are left out. It never changes net worth or the forecast.
        """
        from core.services.shared.base_currency import get_user_base_code

        target_age = int(target_age or self.config["DEFAULT_RETIREMENT_AGE"])
        rate = max(_to_float(self.config["DEFAULT_WITHDRAWAL_RATE"]), 0.0001)
        annual_expenses = max(1.0, avg_monthly_expenses * 12.0)
        required_nest_egg = annual_expenses / rate
        readiness_pct = min(100.0, max(0.0, (investable_12m / required_nest_egg) * 100.0))
        return {
            "target_age": target_age,
            "years_to_retirement": self._years_to_retirement(target_age),
            "required_nest_egg_base": round(required_nest_egg, 2),
            "investable_assets_base": round(investable_12m, 2),
            "readiness_pct": round(readiness_pct, 1),
            "assumption": {
                "key": "scenario_planner_retirement_assumption",
                "withdrawal_rate_pct": round(rate * 100.0, 2),
                "multiplier": round(1.0 / rate, 1),
                "annual_expenses": round(annual_expenses, 2),
                "currency": get_user_base_code(self.user),
            },
        }
