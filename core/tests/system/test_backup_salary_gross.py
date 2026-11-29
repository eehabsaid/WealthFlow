"""SalaryEntry.gross survives backup -> delete -> restore (empty gross stays empty)."""

import os
import shutil
import tempfile
from decimal import Decimal

from django.contrib.auth import get_user_model
from django.core.management import call_command
from django.test import TestCase

from core.models import Company, SalaryEntry


class SalaryGrossBackupTests(TestCase):
    def test_round_trip(self):
        user = get_user_model().objects.create_user(username="bk_gross_user", password="Pw123456!")
        co = Company.objects.create(owner=user, name="Acme", display_name="Acme")
        SalaryEntry.objects.create(company=co, year=2025, month="January", paid=Decimal("10000"),
                                   expected=Decimal("10000"), gross=Decimal("13500.25"))
        SalaryEntry.objects.create(company=co, year=2025, month="February", paid=Decimal("10000"), expected=Decimal("10000"))
        tmp = tempfile.mkdtemp()
        try:
            call_command("backup_data", output=tmp, filename="g.wfbackup", no_compress=True)
            SalaryEntry.objects.all().delete()
            call_command("restore_data", os.path.join(tmp, "g.wfbackup"))
            rows = {e.month: e.gross for e in SalaryEntry.objects.filter(company__owner=user)}
            self.assertEqual(rows, {"January": Decimal("13500.25"), "February": None})
        finally:
            shutil.rmtree(tmp)
