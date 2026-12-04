"""
tests/core/crud_verifier.py — real, API-verified CRUD checking.

CRUD checks used to report a perfect score whenever no Python exception was thrown, even when a guarded JS call
(`if (typeof saveX === 'function') saveX();`) silently did nothing. This module fetches the entity's list through
its real API before and after each UI action and checks what genuinely changed.

    checker = CrudVerifier(context.page, api_list_url="/api/balance/", list_key="entries")
    before_ids = checker.snapshot_ids()                       # raises when the list cannot be read
    # ... UI actions that create a row ...
    created = checker.verify_created(before_ids, match_field="title", expected_value=title)
    updated = checker.verify_field_updated(created.new_id, "title", new_title)
    deleted = checker.verify_deleted(created.new_id)
    reporter.record_crud(entity_name, checker.steps_passed, checker.steps_total)

A failed API call is never treated as "no rows": it fails the step with its own message (an unreadable list used to
make verify_deleted report "confirmed removed", and made every existing row look newly created).
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Any, Optional

_ATTEMPTS = 4  # the UI save / delete can still be in flight when the first fetch runs: poll instead of one snapshot
_POLL_MS = 500


def _values_match(actual: Any, expected: Any) -> bool:
    """Numeric-tolerant comparison (API returns 50 or '50.00', the test literal is '50'); strings compared exactly."""
    try:
        return abs(float(actual) - float(expected)) < 0.01
    except (TypeError, ValueError):
        return str(actual).strip() == str(expected).strip()


@dataclass
class StepResult:
    passed: bool
    detail: str
    new_id: Optional[int] = None


class CrudVerifier:
    def __init__(self, page, api_list_url: str, list_key: str, id_field: str = "id"):
        self.page = page
        self.api_list_url = api_list_url
        self.list_key = list_key
        self.id_field = id_field
        self.steps_passed = 0
        self.steps_total = 0

    def _fetch_list(self) -> Optional[list]:
        """The rows, or None when the call failed / the response has no `list_key` list."""
        try:
            data = self.page.evaluate(
                """async (url) => {
                    const res = await fetch(url);
                    if (!res.ok) return null;
                    return await res.json();
                }""",
                self.api_list_url,
            )
        except Exception:
            return None
        rows = data.get(self.list_key) if isinstance(data, dict) else data
        return rows if isinstance(rows, list) else None

    def _poll(self, done) -> tuple[Optional[list], bool]:
        """Fetch until done(rows) is true. Returns (last rows or None, whether the last fetch itself failed)."""
        rows: Optional[list] = None
        for attempt in range(_ATTEMPTS):
            rows = self._fetch_list()
            if rows is not None and done(rows):
                break
            if attempt < _ATTEMPTS - 1:
                self.page.wait_for_timeout(_POLL_MS)
        return rows, rows is None

    def _unreadable(self) -> StepResult:
        self._step(False)
        return StepResult(False, f"Could not read {self.api_list_url} (request failed or unexpected response).")

    def snapshot_ids(self) -> set:
        rows = self._fetch_list()
        if rows is None:
            raise RuntimeError(f"Could not read {self.api_list_url} to snapshot existing rows.")
        return {item.get(self.id_field) for item in rows}

    def _step(self, passed: bool):
        self.steps_total += 1
        if passed:
            self.steps_passed += 1

    def verify_created(self, before_ids: set, match_field: str, expected_value: Any) -> StepResult:
        """Exactly one new row appeared via the real API and its match_field equals what was submitted."""
        rows, failed = self._poll(lambda r: {i.get(self.id_field) for i in r} - before_ids)
        if failed:
            return self._unreadable()
        new_ids = {i.get(self.id_field) for i in rows} - before_ids
        if not new_ids:
            self._step(False)
            return StepResult(False, f"No new row found via {self.api_list_url} after create action.")

        new_id = next(iter(new_ids))
        new_item = next((i for i in rows if i.get(self.id_field) == new_id), None)
        if new_item is None:
            self._step(False)
            return StepResult(False, f"New id {new_id} appeared but row lookup failed.", new_id)

        actual = new_item.get(match_field)
        ok = _values_match(actual, expected_value)
        self._step(ok)
        detail = (
            f"Created row id={new_id}, {match_field}='{actual}' matches expected."
            if ok
            else f"Created row id={new_id}, but {match_field}='{actual}' != expected '{expected_value}'."
        )
        return StepResult(ok, detail, new_id)

    def verify_field_updated(self, item_id: Optional[int], field: str, expected_value: Any) -> StepResult:
        if item_id is None:
            self._step(False)
            return StepResult(False, "No item id to check update against (create step failed earlier).")

        def updated(rows):
            item = next((i for i in rows if i.get(self.id_field) == item_id), None)
            return item is not None and _values_match(item.get(field), expected_value)

        rows, failed = self._poll(updated)
        if failed:
            return self._unreadable()
        item = next((i for i in rows if i.get(self.id_field) == item_id), None)
        if item is None:
            self._step(False)
            return StepResult(False, f"Row id={item_id} not found when checking update.")

        actual = item.get(field)
        ok = _values_match(actual, expected_value)
        self._step(ok)
        detail = (
            f"Row id={item_id} {field}='{actual}' matches expected after edit."
            if ok
            else f"Row id={item_id} {field}='{actual}' != expected '{expected_value}' after edit."
        )
        return StepResult(ok, detail, item_id)

    def verify_deleted(self, item_id: Optional[int]) -> StepResult:
        if item_id is None:
            self._step(False)
            return StepResult(False, "No item id to check deletion against (create step failed earlier).")

        rows, failed = self._poll(lambda r: not any(i.get(self.id_field) == item_id for i in r))
        if failed:
            return self._unreadable()
        ok = not any(i.get(self.id_field) == item_id for i in rows)
        self._step(ok)
        detail = (
            f"Row id={item_id} confirmed removed via {self.api_list_url}."
            if ok
            else f"Row id={item_id} still present via {self.api_list_url} after delete action."
        )
        return StepResult(ok, detail, item_id)

    def add_manual_step(self, passed: bool):
        """For steps the API cannot show (modal opened, balance moved, ...): keeps the denominator honest."""
        self._step(passed)
