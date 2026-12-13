"""Copies the source account's records into an empty account inside one transaction."""

from django.db import transaction

from core.models import AppSettings, Bank, Company, UserProfile
from core.services.demo_data.chats import copy_chats
from core.services.demo_data.cloner import Cloner
from core.services.demo_data.context import DemoContext, DemoDataError
from core.services.demo_data.copy_money import copy_money
from core.services.demo_data.copy_wealth import copy_wealth
from core.services.demo_data.extras import add_extras
from core.services.demo_data.files import copy_files
from core.services.demo_data.scrub import Scrubber

# Only harmless personal preferences; provider URLs and headers may hold secrets.
SAFE_SETTINGS = ("cert_expiry_warning_days", "reminder_check_enabled")


def _preferences(source, target) -> None:
    """Amounts are stored in the source's base currency, so the target must use the same one."""
    original = UserProfile.objects.filter(user=source).first()
    if original and original.preferred_currency:
        UserProfile.objects.update_or_create(
            user=target, defaults={"preferred_currency": original.preferred_currency})
    for row in AppSettings.objects.filter(owner=source, key__in=SAFE_SETTINGS):
        AppSettings.objects.get_or_create(owner=target, key=row.key, defaults={"value": row.value})


def seed_demo_data(source, target, factor="0.73", today=None, extras=True) -> dict:
    """Returns {record label: number created}. Refuses a target that already has banks or employers."""
    if source.pk == target.pk:
        raise DemoDataError("Source and target must be different users.")
    if Bank.objects.filter(owner=target).exists() or Company.objects.filter(owner=target).exists():
        raise DemoDataError(f"User '{target.username}' already has banks or employers; nothing was changed.")
    with transaction.atomic():
        _preferences(source, target)
        cloner = Cloner(source, target, Scrubber(factor))
        copy_money(cloner)
        copy_wealth(cloner)
        copy_files(cloner)
        if extras:
            ctx = DemoContext(target, today)
            add_extras(ctx)
            ctx.client.logout()
            cloner.counts.update(ctx.counts)
        copy_chats(cloner)
    return {label: number for label, number in cloner.counts.items() if number}
