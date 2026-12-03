"""Deterministic E2E fixtures, applied to the DISPOSABLE test database only.

Run by scripts/run_full_e2e.py right after `migrate`, so the suite never depends on whatever
state the developer's local db.sqlite3 happens to be in (and works when db.sqlite3 is untracked).
It also provisions funded bank/cash entries for the financial CRUD checks in that disposable copy.

Rules: never touches db.sqlite3 (refuses to run against it), never calls set_password on an existing user,
only creates what is missing, and always resets the billing scenario state for `testuser`.

Standalone use (when you start the server and the suite yourself instead of `python scripts/run_full_e2e.py`):
    python scripts/e2e_seed.py --db db_e2e.sqlite3        # an existing, migrated copy of db.sqlite3 (never db.sqlite3 itself)
    $env:WEALTHFLOW_DB_NAME = "db_e2e.sqlite3"; python manage.py runserver --noreload   # PowerShell: same DB for the server
`--db` is the same thing as setting the WEALTHFLOW_DB_NAME environment variable.
"""

import os
import sys
from datetime import timedelta

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
os.environ.setdefault("DJANGO_SETTINGS_MODULE", "wealthflow.settings")

ADMIN = ("eehab_said", "Eehabdev1")
TESTER = ("testuser", "Eehabdev1")
FILLER_USERS = 3
LAPSED = ("lapsed_user", "Eehabdev1")  # trial ended yesterday: drives the deterministic "lapsed trial locks the app" E2E


def _ensure_plans():
    from core.models import Plan

    if not Plan.objects.filter(is_active=True).exists():
        Plan.objects.get_or_create(code="basic", defaults={"name": "Basic", "sort_order": 1})
        Plan.objects.get_or_create(code="pro", defaults={"name": "Pro", "sort_order": 2, "allows_ai_workspace": True})


def _ensure_user(username, password, *, admin):
    from axes.models import AccessAttempt
    from django.contrib.auth import get_user_model

    from core.models import UserProfile

    User = get_user_model()
    user = User.objects.filter(username=username).first()
    if user is None:
        user = User.objects.create_user(username=username, email=f"{username}@example.test", password=password)
        if admin:
            user.is_staff = user.is_superuser = True
            user.save(update_fields=["is_staff", "is_superuser"])
    elif not admin and not user.check_password(password):
        user.set_password(password)
        user.save(update_fields=["password"])
    if admin:
        UserProfile.objects.filter(user=user).update(is_sysadmin=True)
    # A fresh account opens the onboarding wizard, a modal that covers the page and swallows every click of a UI step.
    # Seeded users are established accounts (the real db.sqlite3 has the wizard completed).
    UserProfile.objects.filter(user=user).update(onboarding_completed=True)
    AccessAttempt.objects.filter(username=username).delete()
    return user


def _reset_billing_tester(user):
    from django.utils import timezone

    from core.models import PagePermission, Subscription
    from core.services.billing.subscription_service import SubscriptionService

    PagePermission.objects.filter(user=user).delete()
    Subscription.objects.filter(owner=user).delete()
    sub = SubscriptionService.start_trial(user)
    sub.trial_end = timezone.now() + timedelta(days=10)
    sub.save(update_fields=["trial_end", "updated_at"])


def _reset_lapsed_user(user):
    from django.utils import timezone

    from core.models import PagePermission, Subscription
    from core.services.billing.subscription_service import SubscriptionService

    PagePermission.objects.filter(user=user).delete()
    Subscription.objects.filter(owner=user).delete()
    sub = SubscriptionService.start_trial(user)
    sub.status = "trialing"
    sub.trial_end = timezone.now() - timedelta(days=1)
    sub.save(update_fields=["status", "trial_end", "updated_at"])


def _reset_ai_choices():
    """A copy of the developer's db.sqlite3 carries his own per-user Ask/Agent choice; Agent mode skips the instant-answer engine,
    so every AI E2E step would silently test the model path instead. The disposable DB always starts on Ask."""
    from ai.models import AISetting

    AISetting.objects.filter(key="ai_chat_mode").delete()


def _ensure_financial_fixtures(user):
    from core.models import BalanceEntry, Bank, Currency
    from core.services.shared.base_currency import get_user_base_code
    from tests.modules.financial_fixtures import (CASH_BALANCE_TITLE,
                                                  DESTINATION_BALANCE_TITLE,
                                                  DESTINATION_BANK_NAME,
                                                  FIXTURE_BALANCE,
                                                  SOURCE_BALANCE_TITLE,
                                                  SOURCE_BANK_NAME)

    currency_code = get_user_base_code(user)
    currency = Currency.objects.filter(owner=user, code__iexact=currency_code).first()
    if currency is None:
        raise RuntimeError(f"E2E user has no owned {currency_code} currency.")

    source, _ = Bank.objects.get_or_create(
        owner=user, name=SOURCE_BANK_NAME, defaults={"order": -100}
    )
    destination, _ = Bank.objects.get_or_create(
        owner=user, name=DESTINATION_BANK_NAME, defaults={"order": -99}
    )
    BalanceEntry.objects.update_or_create(
        owner=user,
        title=SOURCE_BALANCE_TITLE,
        defaults={
            "balance_type": BalanceEntry.BalanceType.BANK,
            "bank": source,
            "currency": currency,
            "amount": FIXTURE_BALANCE,
        },
    )
    BalanceEntry.objects.update_or_create(
        owner=user,
        title=DESTINATION_BALANCE_TITLE,
        defaults={
            "balance_type": BalanceEntry.BalanceType.BANK,
            "bank": destination,
            "currency": currency,
            "amount": "0.00",
        },
    )
    BalanceEntry.objects.update_or_create(
        owner=user,
        title=CASH_BALANCE_TITLE,
        defaults={
            "balance_type": BalanceEntry.BalanceType.CASH,
            "bank": source,
            "currency": currency,
            "amount": FIXTURE_BALANCE,
        },
    )


def _apply_db_argument(argv: list[str]) -> None:
    """`--db NAME` / `--db=NAME` -> WEALTHFLOW_DB_NAME (must happen before Django reads the settings)."""
    for i, arg in enumerate(argv):
        if arg == "--db" and i + 1 < len(argv):
            os.environ["WEALTHFLOW_DB_NAME"] = argv[i + 1]
        elif arg.startswith("--db="):
            os.environ["WEALTHFLOW_DB_NAME"] = arg.split("=", 1)[1]


def main() -> int:
    import django

    _apply_db_argument(sys.argv[1:])
    django.setup()
    from django.conf import settings

    name = os.path.basename(str(settings.DATABASES["default"]["NAME"]))
    if name == "db.sqlite3":
        print("[e2e_seed] refusing to seed db.sqlite3 (your real data). Either:\n"
              "  1) python scripts/run_full_e2e.py     (recommended: copies, migrates, seeds, starts the server and runs the suite), or\n"
              "  2) python scripts/e2e_seed.py --db <disposable copy>.sqlite3   and start the server with WEALTHFLOW_DB_NAME set to the same file.")
        return 2
    _ensure_plans()
    _reset_ai_choices()
    admin = _ensure_user(*ADMIN, admin=True)
    _ensure_financial_fixtures(admin)
    _reset_billing_tester(_ensure_user(*TESTER, admin=False))
    _reset_lapsed_user(_ensure_user(*LAPSED, admin=False))
    for n in range(1, FILLER_USERS + 1):   # enough users for the token-limit table's Show all / Show less step (needs more than 5)
        _ensure_user(f"e2e_filler_{n}", "Eehabdev1", admin=False)
    print(
        f"[e2e_seed] seeded {name}: plans, {ADMIN[0]} (sysadmin), {TESTER[0]} (10-day trial, no page permissions), "
        f"{LAPSED[0]} (trial ended yesterday)"
    )
    return 0


if __name__ == "__main__":
    sys.exit(main())
