"""Signs the journey in as the owner of the real data, inside the disposable copy only.

An empty throw-away account would walk empty screens and prove very little, so the journey
uses the account with the most expenses and gives it a one-run password in the COPY.
"""

import os
import secrets
import subprocess
import sys

from tests.human.store import ROOT, db_path, scalar

FALLBACK_USERNAME = "human_tester"

_SETUP = """
import os
from axes.models import AccessAttempt
from django.contrib.auth.models import User
from core.models import UserProfile
user, _ = User.objects.get_or_create(username=os.environ["HUMAN_USER"], defaults={"email": "human@example.test"})
user.is_staff = user.is_superuser = user.is_active = True
user.set_password(os.environ["HUMAN_PASSWORD"])
user.save()
UserProfile.objects.filter(user=user).update(is_sysadmin=True, onboarding_completed=True)
AccessAttempt.objects.filter(username=user.username).delete()
"""


def data_owner():
    name = scalar(
        "SELECT u.username FROM auth_user u JOIN core_expense e ON e.owner_id = u.id "
        "GROUP BY u.id ORDER BY count(*) DESC LIMIT 1"
    )
    return name or FALLBACK_USERNAME


def create_tester():
    db_path()  # refuses to touch the real database
    username, password = data_owner(), f"Hq!{secrets.token_urlsafe(12)}9"
    env = dict(os.environ, HUMAN_USER=username, HUMAN_PASSWORD=password)
    subprocess.run([sys.executable, "manage.py", "shell", "-c", _SETUP], cwd=ROOT, env=env, check=True)
    return username, password
