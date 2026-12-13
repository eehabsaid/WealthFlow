"""python manage.py seed_demo_data --username testuser --source <username>"""

from django.contrib.auth import get_user_model
from django.core.management.base import BaseCommand, CommandError

from core.services.demo_data import DemoDataError, seed_demo_data


class Command(BaseCommand):
    help = "Fill an empty account with disguised demonstration data shaped like another account."

    def add_arguments(self, parser):
        parser.add_argument("--username", required=True, help="Empty account to fill")
        parser.add_argument("--source", required=True, help="Account to copy the shape from (read only)")
        parser.add_argument("--factor", default="0.73", help="Every money amount is multiplied by this")

    def handle(self, *args, **options):
        users = get_user_model().objects
        found = {key: users.filter(username=options[key]).first() for key in ("source", "username")}
        for key, user in found.items():
            if user is None:
                raise CommandError(f"No user named '{options[key]}'.")
        try:
            counts = seed_demo_data(found["source"], found["username"], options["factor"])
        except DemoDataError as exc:
            raise CommandError(str(exc)) from exc
        for label, number in sorted(counts.items()):
            self.stdout.write(f"{label}: {number}")
        self.stdout.write(self.style.SUCCESS(f"Demo data created for {options['username']}."))
