"""The E2E CRUD verifier must never read an unreadable API as 'no rows' (that used to pass delete checks)."""
from django.test import SimpleTestCase

from tests.core.crud_verifier import CrudVerifier


class FakePage:
    """evaluate() pops the next canned API answer (None = request failed); wait_for_timeout does nothing."""

    def __init__(self, *answers):
        self.answers = list(answers)
        self.calls = 0

    def evaluate(self, script, arg=None):
        self.calls += 1
        return self.answers.pop(0) if len(self.answers) > 1 else self.answers[0]

    def wait_for_timeout(self, ms):
        pass


def rows(*ids):
    return {"items": [{"id": i, "amount": "50.00"} for i in ids]}


def verifier(*answers):
    return CrudVerifier(FakePage(*answers), "/api/things/", "items")


class CrudVerifierTests(SimpleTestCase):
    def test_unreadable_list_fails_the_delete_step_instead_of_passing(self):
        v = verifier(None)
        result = v.verify_deleted(7)
        self.assertFalse(result.passed)
        self.assertIn("Could not read", result.detail)
        self.assertEqual((v.steps_passed, v.steps_total), (0, 1))

    def test_delete_polls_until_the_row_is_gone(self):
        v = verifier(rows(7), rows(7), rows())
        self.assertTrue(v.verify_deleted(7).passed)

    def test_row_that_never_disappears_fails(self):
        self.assertFalse(verifier(rows(7)).verify_deleted(7).passed)

    def test_snapshot_raises_when_the_list_cannot_be_read(self):
        with self.assertRaises(RuntimeError):
            verifier(None).snapshot_ids()

    def test_missing_list_key_is_an_error_not_an_empty_list(self):
        with self.assertRaises(RuntimeError):
            verifier({"other": []}).snapshot_ids()

    def test_create_and_update_checks(self):
        created = verifier(rows(1), rows(1, 2)).verify_created({1}, "amount", "50")
        self.assertEqual((created.passed, created.new_id), (True, 2))
        self.assertFalse(verifier(None).verify_created({1}, "amount", "50").passed)
        self.assertTrue(verifier(rows(2)).verify_field_updated(2, "amount", "50.00").passed)
        self.assertFalse(verifier(None).verify_field_updated(2, "amount", "50").passed)
